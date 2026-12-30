"""Codex CLI adapter for the same independent Scout research branches."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import threading
import time
from pathlib import Path

from dsh_team import research, stop
from team import plan


class Codex:
    def __init__(self, folder, model=None, env=None):
        self.folder = Path(folder).resolve()
        self.folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.model = model
        self.env = env

    def __call__(self, name, prompt, cap, seconds):
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            raise ValueError("unsafe task name")
        d = self.folder / name
        d.mkdir(mode=0o700)
        work = d / "work"
        work.mkdir()
        cmd = [
            "codex",
            "exec",
            "--ephemeral",
            "--skip-git-repo-check",
            "--no-read-memories",
            "--no-subagents",
            "--web-search",
            "live" if cap else "disabled",
            "-s",
            "read-only",
            "--effort",
            "medium",
            "--json",
            "-o",
            str(d / "answer.md"),
        ]
        if self.model:
            cmd += ["-m", self.model]
        cmd += ["-"]
        start = time.time()
        result = dict(
            start=start,
            urls=[],
            queries=[],
            tools=[],
            calls=0,
            events=0,
            text="",
            error="no final",
            usage=None,
        )
        # The CLI reports a single batch as multiple web_search events.
        in_batch = False
        with subprocess.Popen(
            cmd,
            cwd=work,
            env=self.env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            start_new_session=True,
        ) as proc:
            timer = threading.Timer(seconds, stop, args=(proc,))
            timer.start()
            try:
                proc.stdin.write(prompt)
                proc.stdin.close()
                for line in proc.stdout:
                    event = json.loads(line)
                    item = event.get("item", {})
                    kind = item.get("type")
                    if event["type"] == "turn.completed":
                        result["usage"] = event["usage"]
                    if event["type"] == "item.started" and kind == "tool_call":
                        in_batch = False
                    if (
                        event["type"] == "item.started"
                        and kind == "web_search"
                        and not in_batch
                    ):
                        result["calls"] += 1
                        in_batch = True
                        if result["calls"] > cap:
                            result["error"] = "call limit"
                            stop(proc)
                            break
                    if event["type"] != "item.completed":
                        continue
                    if kind == "tool_call":
                        in_batch = False
                    if kind == "mcp_tool_call":
                        result["tools"].append([item["tool"], item.get("status")])
                    if kind == "web_search":
                        result["events"] += 1
                        action = item.get("action", {})
                        if action.get("type") == "search":
                            result["queries"].extend(
                                action.get("queries") or [item.get("query", "")]
                            )
                        else:
                            for row in item.get("results", []):
                                if row.get("url") and str(
                                    row.get("snippet", "")
                                ).startswith("Total lines:"):
                                    result["urls"].append(row["url"])
                code = proc.wait()
            finally:
                timer.cancel()
                stop(proc)
        if code == 0 and (d / "answer.md").is_file():
            result.update(error=None, text=(d / "answer.md").read_text(encoding="utf8"))
        elif result["error"] == "no final":
            result["error"] = (
                "timeout" if time.time() - start >= seconds else f"exit {code}"
            )
        (d / "prompt.txt").write_text(prompt, encoding="utf8")
        result["end"] = time.time()
        (d / "result.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8"
        )
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--budget", type=int, default=48)
    parser.add_argument("--parallel", type=int, default=3)
    parser.add_argument("--seconds", type=int, default=900)
    parser.add_argument("--model")
    args = parser.parse_args()
    schedule = plan(args.question, args.budget, args.parallel)
    if args.seconds < 1:
        parser.error("seconds must be positive")
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    research(schedule, Codex(args.out, args.model), args.seconds)
