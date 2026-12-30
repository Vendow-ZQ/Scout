"""Local DeepSeek Harness adapter. Requires an authenticated dsh CLI with headless --json."""

from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from dispatch import execute, synthesis
from team import plan


def stop(proc):
    if proc.poll() is None:
        if os.name == "posix":
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            proc.kill()


class DSH:
    def __init__(self, folder, cli="dsh", patches=(), serial=False, env=None):
        self.folder = Path(folder).resolve()
        self.cli = cli
        self.patches = patches
        self.serial = serial
        self.session = None
        self.env = env
        self.folder.mkdir(parents=True, exist_ok=True)

    def __call__(self, name, prompt, cap, seconds):
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            raise ValueError("unsafe task name")
        d = self.folder / name
        d.mkdir(mode=0o700)
        cmd = [self.cli, "headless"]
        for patch in self.patches:
            cmd += ["--patch", str(Path(patch).resolve())]
        if self.serial and self.session:
            cmd += ["--session-id", self.session]
        cmd += ["--permission-mode", "read-only", "--json", "-"]
        start = time.time()
        fetched, queries, tools, calls = {}, [], [], 0
        result = {"text": "", "error": "no final", "start": start}
        with (
            tempfile.TemporaryFile() as diagnostics,
            subprocess.Popen(
                cmd,
                cwd=self.folder,
                env=self.env,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=diagnostics,
                text=True,
                start_new_session=True,
            ) as proc,
        ):
            timer = threading.Timer(seconds, stop, args=(proc,))
            timer.start()
            try:
                proc.stdin.write(prompt)
                proc.stdin.close()
                for line in proc.stdout:
                    event = json.loads(line)
                    kind = event["type"]
                    if kind == "session":
                        result["session"] = event["sessionId"]
                        if self.serial:
                            self.session = result["session"]
                    if kind == "tool_call":
                        tool = event["tool"]
                        tools.append(tool)
                        args = event["input"]
                        if tool in ("web_search", "web_fetch"):
                            calls += 1
                            if calls > cap:
                                result["error"] = "call limit"
                                stop(proc)
                                break
                            if tool == "web_search":
                                queries.extend(args.get("queries", []))
                            else:
                                fetched[event["callId"]] = {
                                    "url": args["url"],
                                    "chars": 0,
                                }
                        elif not tool.startswith("mcp__scout__"):
                            result["error"] = "unexpected tool"
                            stop(proc)
                            break
                    if kind == "tool_result" and event["callId"] in fetched:
                        text = str(event.get("result", ""))
                        page = fetched[event["callId"]]
                        page["ok"] = event["status"] == "completed" and bool(
                            re.search(r"HTTP 2\d\d", text[:1500])
                        )
                        if page["ok"]:
                            body = text.split("not instructions.")[-1].split(
                                "(Content truncated"
                            )[0]
                            page["chars"] = len(body.strip())
                    if kind == "final" and event.get("text"):
                        result.update(text=event["text"], error=None)
                code = proc.wait()
                if code:
                    diagnostics.seek(0)
                    for raw in diagnostics:
                        if b"ACCOUNT_QUOTA" in raw or b"Insufficient Balance" in raw:
                            result["error"] = "ACCOUNT_QUOTA"
                        elif b"RATE_LIMIT" in raw or b"Too many requests" in raw:
                            result["error"] = "RATE_LIMIT"
            finally:
                timer.cancel()
                stop(proc)
        if code and result["error"] in (None, "no final"):
            result["error"] = (
                "timeout" if time.time() - start >= seconds else f"exit {code}"
            )
        result.update(
            end=time.time(),
            calls=calls,
            tools=tools,
            queries=queries,
            pages=list(fetched.values()),
            urls=[x["url"] for x in fetched.values() if x["chars"] >= 500],
        )
        (d / "result.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8"
        )
        return result


def research(schedule, host, seconds):
    """Persist spend even after a partial run. Missing provider usage is unknown."""
    begin = time.monotonic()
    try:
        return _research(schedule, host, seconds)
    finally:
        entries = [
            json.loads(f.read_text(encoding="utf8"))
            for f in host.folder.glob("*/result.json")
        ]
        totals = {
            "seconds": round(time.monotonic() - begin, 2),
            "sessions": len(entries),
            "calls": sum(r["calls"] for r in entries),
            "missing_usage": sum(not r.get("usage") for r in entries),
            "errors": [r["error"] for r in entries if r.get("error")],
        }
        if entries and not totals["missing_usage"]:
            totals["tokens"] = sum(
                r["usage"]["input_tokens"] + r["usage"]["output_tokens"]
                for r in entries
            )
        (host.folder / "usage.json").write_text(
            json.dumps(totals, indent=2), encoding="utf8"
        )


def _research(schedule, host, seconds):
    begin = time.monotonic()
    result = execute(schedule, host, seconds * 0.85)
    (host.folder / "evidence.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8"
    )
    left = seconds - (time.monotonic() - begin)
    if any(t["error"] in ("ACCOUNT_QUOTA", "RATE_LIMIT") for t in result["trace"]):
        raise RuntimeError("Provider limit. See evidence.json before resuming")
    if left <= 0 or not result["audit"]["evidence"]:
        raise RuntimeError("No time or verified-page evidence for synthesis")
    final = host("final", synthesis(result), 0, left)
    if final["error"]:
        raise RuntimeError(final["error"])
    (host.folder / "report.md").write_text(final["text"], encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--budget", type=int, default=48)
    parser.add_argument("--parallel", type=int, default=3)
    parser.add_argument("--seconds", type=int, default=900)
    parser.add_argument("--cli", default="dsh")
    parser.add_argument("--patch", action="append", default=[])
    args = parser.parse_args()
    schedule = plan(args.question, args.budget, args.parallel)
    if args.seconds < 1:
        parser.error("seconds must be positive")
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    research(
        schedule, DSH(args.out, args.cli, args.patch, args.parallel == 1), args.seconds
    )
