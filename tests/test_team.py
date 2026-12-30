import sys
import threading
import unittest
from pathlib import Path

ROOT = (
    Path(__file__).resolve().parents[1] / "plugins/scout/skills/scout-research/scripts"
)
sys.path.insert(0, str(ROOT))
from dispatch import execute, parse_rows
from team import plan, review


class TeamTest(unittest.TestCase):
    def test_route(self):
        for question, key in [
            ("AI 行业趋势", "ai"),
            ("AI 产品对比", "competition"),
            ("AI 实验研究", "science"),
            ("住房行业趋势", "market"),
        ]:
            self.assertEqual(plan(question)["profile"], key)
        for q, b, p in [("", 48, 1), ("住房", 0, 1), ("AI", 1000, 1), ("x", 3, 0)]:
            with self.assertRaises(ValueError):
                plan(q, b, p)

    def test_budget(self):
        for n in range(2, 101):
            schedule = plan("AI", n, 2)
            self.assertEqual(sum(t["limit"] for t in schedule["tasks"]), n)
            self.assertEqual(schedule["tasks"][-1]["id"], "challenge")
            self.assertGreater(
                schedule["tasks"][-1]["wave"], schedule["tasks"][-2]["wave"]
            )
            self.assertTrue(all(t["limit"] > 0 for t in schedule["tasks"]))
        self.assertTrue(plan("AI", 3)["deferred"])

    def test_urls(self):
        line = "业务|support|company|2025|p3|https://host/doc#s|claim"
        rows, gaps = parse_rows(
            "buyers", line + "\n" + line.replace("host", "spoof"), ["https://host/doc"]
        )
        self.assertEqual((len(rows), len(gaps)), (1, 1))
        data = [*rows, *rows, dict(rows[0], branch="labs", url="https://other/doc"), {}]
        a = review(plan("AI"), data, 49)
        self.assertEqual(a["rejected"], [3])
        self.assertEqual(a["matrix"]["buyers"]["业务"], 1)
        self.assertEqual(a["overrun"], 1)
        self.assertEqual(a["next"], "stop")
        self.assertIn("业务 缺跨分支独立支持", a["gaps"])
        data[2]["origin"] = "different"
        data.append(
            dict(rows[0], branch="challenge", stance="counter", claim="contradiction")
        )
        self.assertFalse(any("业务" in x for x in review(plan("AI"), data)["gaps"]))

    def test_workers(self):
        gate = threading.Barrier(3, timeout=3)
        order = []

        def run(name, prompt, limit, timeout):
            if name in ("buyers", "science", "labs"):
                gate.wait()
            order.append(name)
            if name.startswith(("review_", "follow_")):
                return dict(calls=0)
            if name == "users":
                raise TimeoutError()
            if name == "challenge":
                self.assertIn("buyers claim", prompt)
            return dict(
                calls=1,
                urls=["https://example.org/" + name],
                text=f"产品|support|{name}|2026|p1|https://example.org/{name}|{name} claim",
            )

        result = execute(plan("AI"), run)
        self.assertEqual(order[5:7], ["challenge", "review_0"])
        self.assertEqual(result["audit"]["next"], "low_gain")
        self.assertEqual(result["audit"]["missing"], ["users"])
        self.assertEqual(len(result["audit"]["evidence"]), 5)

    def test_serial_and_timeout(self):
        def run(*args):
            return {"calls": 1}

        schedule = plan("AI", 10, 1)
        self.assertFalse(execute(schedule, run, 0)["trace"])
        self.assertEqual(
            [r["id"] for r in execute(schedule, run)["trace"] if not r["id"].startswith("follow_")],
            [r["id"] for r in schedule["tasks"]],
        )

    def test_quota_failure_stops_later_waves(self):
        def run(*args):
            return {"calls": 0, "error": "ACCOUNT_QUOTA"}

        result = execute(plan("AI", 60, 1), run)
        self.assertEqual(len(result["trace"]), 1)
        self.assertIn("challenge", result["audit"]["missing"])

    def test_integration(self):
        import json
        from tempfile import TemporaryDirectory
        from dsh_team import research

        class Host:
            def __init__(self, folder):
                self.folder = Path(folder)

            def __call__(self, name, prompt, limit, seconds):
                d = self.folder / name
                d.mkdir()
                text = "需求|support|org|2025|表1|https://host/doc|claim"
                if name == "final":
                    text = "final" if limit == 0 and "claim" in prompt else "error"
                x = {
                    "calls": int(bool(limit)),
                    "error": None,
                    "urls": ["https://host/doc"],
                    "text": text,
                    "usage": {"input_tokens": 3, "output_tokens": 2},
                }
                (d / "result.json").write_text(json.dumps(x))
                return x

        with TemporaryDirectory() as folder:
            host = Host(folder)
            research(plan("教育市场", 10), host, 10)
            self.assertEqual((host.folder / "report.md").read_text(), "final")
            totals = json.loads((host.folder / "usage.json").read_text())
            self.assertEqual(totals["tokens"], totals["sessions"] * 5)
