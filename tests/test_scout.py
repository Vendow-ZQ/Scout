import copy
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/scout"
ROOT = PLUGIN / "skills/scout-research"
sys.path.insert(0, str(ROOT / "scripts"))
import scout


def load(name):
    return json.loads((ROOT / "assets" / (name+".json")).read_text())


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.a = load("baseline")
        self.b = load("followup")

    def test_unrelated_decision(self):
        r = scout.diff(self.a, self.b)
        self.assertEqual([d["status"] for d in r["prior_decisions"]],
                         ["review", "no_change_detected", "review"])
        self.assertEqual(r["metric_changes"]["M1"], {"kind":"not_comparable", "fields":["unit"]})

    def test_no_dangling_ids(self):
        for table, key, bad in [("evidence","source","S4"),("claims","support",["oops"]),
                                ("metrics","evidence","oops"),("decisions","depends",["oops"])]:
            data = copy.deepcopy(self.a)
            data[table][0][key] = bad
            with self.assertRaises(ValueError):
                scout.audit(data)

    def test_no_overwrite(self):
        self.b["sources"][0]["location"] = "different"
        with self.assertRaises(ValueError):
            scout.diff(self.a,self.b)

    def test_expiry(self):
        self.a["claims"][1]["expires"] = self.a["as_of"]
        self.b["claims"][1]["expires"] = self.a["as_of"]
        self.assertIn("freshness_changed", scout.diff(self.a,self.b)["claim_review"]["C2"])

    def test_conflict(self):
        self.b["claims"][0]["support"] = ["E1"]
        r = scout.audit(self.b)
        self.assertEqual(r["claims"]["C1"]["state"], "conflict")
        self.assertEqual(r["claims"]["C3"]["state"], "gap")
        self.assertEqual(r["semantic_verification"],"not_performed")

    def test_missing_not_deleted(self):
        self.b["claims"].pop()
        self.b["decisions"].pop()
        self.assertEqual(scout.diff(self.a,self.b)["claim_review"]["C3"], ["coverage_gap"])

    def test_duplicate_origin(self):
        self.a["claims"][0]["support"].append("E3")
        self.assertEqual(len(scout.audit(self.a)["claims"]["C1"]["supporting_origins"]),1)

    def test_visible_review_and_metric_provenance(self):
        text = scout.report(self.b)
        self.assertIn("待复核 C1", text)
        self.assertIn("新版套餐表行2 (2026-06-01)", text)
        self.assertNotIn("待复核 C2", text)

    def test_disabled_history(self):
        with patch.dict(os.environ, SCOUT_DB=""):
            with self.assertRaises(ValueError):
                scout.archive("list", "example")

    def test_project_and_time(self):
        with self.assertRaises(ValueError):
            scout.diff(self.b,self.a)
        self.b["project"] = "other"
        with self.assertRaises(ValueError):
            scout.diff(self.a,self.b)

    def test_size(self):
        inputs = load("size")
        self.assertEqual(scout.size_market(**inputs),dict(demand=1200000,supply=1250000,difference=-50000))
        for x in (0,1.2,float("nan"),True):
            with self.assertRaises(ValueError):
                scout.size_market(**{**inputs, "coverage":x})

    def test_history(self):
        project = self.a["project"]
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ,SCOUT_DB=str(Path(folder)/"test.sqlite")):
            scout.archive("save",project,snapshot=self.a)
            with self.assertRaises(sqlite3.IntegrityError):
                scout.archive("save",project,snapshot=self.a)
            self.assertEqual(scout.archive("list",project),[self.a["as_of"]])
            self.assertEqual(scout.archive("load",project,self.a["as_of"]),self.a)

    def test_links_and_bundles(self):
        self.assertEqual(list(PLUGIN.rglob("SKILL.md")), [ROOT/"SKILL.md"])
        repo = PLUGIN.parents[1]
        for path in [*PLUGIN.rglob("*.md"), repo/"README.md", *(repo/"docs").glob("*.md")]:
            if "library" in path.parts:
                continue
            for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
                if link.startswith("https:"):
                    continue
                relative, _, anchor = link.partition("#")
                target = path.parent / relative if relative else path
                self.assertTrue(target.exists(), f"{path}: {link}")
                if anchor and target.suffix == ".md":
                    headings = re.findall(r"^#+ (.+)$", target.read_text(), re.MULTILINE)
                    slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                    self.assertIn(anchor, slugs, f"{path}: {link}")
        for file in PLUGIN.rglob("*.json"):
            json.loads(file.read_text())
        for file in PLUGIN.rglob("*.py"):
            compile(file.read_text(),str(file),"exec")

    def test_upstream(self):
        base = ROOT/"references/library"
        inventory = json.loads((PLUGIN/"UPSTREAM.json").read_text())
        actual = {str(p.relative_to(base)) for p in base.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        for name,group in inventory.items():
            self.assertIn(name+"/LICENSE",group["files"])
            for rel,info in group["files"].items():
                actual.remove(rel)
                self.assertEqual(hashlib.sha256((base/rel).read_bytes()).hexdigest(),info["sha256"])
        self.assertFalse(actual)
