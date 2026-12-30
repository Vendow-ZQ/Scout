import sys
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parents[1]
        / "plugins/scout/skills/scout-research/scripts"
    ),
)
from depth import assess, decide, gain, judgments
from dispatch import execute, synthesis
from team import plan, review


class DepthTest(unittest.TestCase):
    def test_target_hostname_boundary(self):
        schedule = plan("AI产业")
        row = {
            "branch": "science",
            "axis": "产品",
            "origin": "MIT",
            "period": "2026",
            "locator": "p1",
            "claim": "f",
            "stance": "support",
            "url": "https://notmit.edu/a",
        }

        def missing():
            return " ".join(assess(schedule, review(schedule, [row]))["science"])

        self.assertIn("mit.edu", missing())
        row["url"] = "https://lab.mit.edu/a"
        self.assertNotIn("mit.edu", missing())
        self.assertIn("harvard.edu", missing())

    def test_transition_needs_new_same_axis_evidence(self):
        rows = [{"axis": "产品"}, {"axis": "业务"}, {"axis": "产品"}]

        def check(ids, status="reversed"):
            return judgments(
                f"产品|价格下降|{status}|{ids}|独立样本",
                ["产品"],
                rows,
                1,
                {"产品": {"claim": "价格上涨"}},
            )

        for invalid in ("1", "2", "3,2", "0", "4", "fake"):
            self.assertFalse(check(invalid))
        self.assertEqual(check("1,3")["产品"]["status"], "reversed")
        self.assertEqual(check("1", "unchanged")["产品"]["claim"], "价格上涨")

    def test_cost_adjusted_change(self):
        old = {"evidence": [{"origin": "a"}], "missing": ["users"], "gaps": []}
        new = {
            "evidence": [{"origin": "a"}, {"origin": "b"}],
            "missing": [],
            "gaps": [],
        }
        self.assertEqual(
            gain(old, new, {"产品": {"status": "weakened"}}, 8)["per_call"], 0.5
        )
        self.assertEqual(gain(new, new, {}, 5)["per_call"], 0)
        self.assertEqual(decide({}, 10, 0, 0), "coverage_met")
        for args, stop in [
            ((2, 0, 0), "budget"),
            ((5, 2, 2), "low_gain"),
            ((5, 0, 4), "round_limit"),
        ]:
            self.assertEqual(decide({"x": ["y"]}, *args), stop)

    def test_auto_refill_and_conclusion_change(self):
        def host(key, prompt, limit, left):
            if key.startswith("review_"):
                self.assertEqual(limit, 0)
                line = (
                    "业务|强|initial|1|意愿"
                    if key == "review_0"
                    else "业务|分化|weakened|2|实际采购收缩"
                )
                return {"calls": 0, "text": line}
            if key == "buyers":
                return {
                    "calls": 1,
                    "text": "业务|support|a|2026|p1|https://a.net|意愿",
                    "urls": ["https://a.net"],
                }
            if key == "follow_1_challenge":
                self.assertIn("缺反证", prompt)
                return {
                    "calls": 1,
                    "text": "业务|counter|b|2026|p1|https://b.net|收缩",
                    "urls": ["https://b.net"],
                }
            return {"calls": 1}

        out = execute(plan("AI", 60, 3), host)
        self.assertEqual(out["history"][1]["gain"]["changed"], ["业务"])
        self.assertEqual(out["audit"]["next"], "low_gain")
        self.assertFalse(out["audit"]["sufficient"])
        self.assertLessEqual(out["spent"], 60)
        self.assertEqual(out["audit"]["evidence"][1]["branch"], "challenge")

    def test_synthesis_counts_unmatched_before_structural_review(self):
        out = execute(
            plan("AI", 2),
            lambda *args: {
                "calls": 1,
                "text": "业务|support|org|2026|p1|https://a.example|claim\n缺口：原页",
            },
        )
        self.assertEqual(out["audit"]["rejected"], [])
        self.assertIn("候选证据行约 2 条", synthesis(out))

    def test_limits_across_budgets(self):
        for budget in range(2, 65):
            out = execute(
                plan("AI", budget, 3), lambda key, p, cap, left: {"calls": cap}
            )
            self.assertEqual(out["spent"], budget)
            self.assertFalse(out["history"][0].get("followup"))
