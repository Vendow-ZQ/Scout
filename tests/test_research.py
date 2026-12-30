import copy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]/"plugins/scout/skills/scout-research"
sys.path.insert(0,str(ROOT/"scripts"))
import scout
from research import work, plan


class ResearchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, SCOUT_DB=str(Path(tmp.name)/"db"))
        env.start()
        self.addCleanup(env.stop)
        self.a = json.loads((ROOT/"assets/baseline.json").read_text())
        self.name = self.a["project"]
        self.date = "2026-08-01"
        scout.archive("save", self.name, snapshot=self.a)
        self.b = work(self.name, "start", self.date)
        self.obs = dict(self.a["sources"][0],**{k:v for k,v in self.a["evidence"][0].items() if k!="id"})
        self.obs.update(claim="C1",relation="support",observed=self.date)

    def record(self, changes, rev=1):
        return work(self.name,"record",self.date,rev,changes)

    def test_recapture(self):
        r = self.record({"observations":[self.obs,self.obs]})
        self.assertEqual(r["added"][0],r["added"][1])
        self.assertEqual(len(r["snapshot"]["claims"][0]["support"]),1)
        self.assertEqual(r["delta"]["claim_review"],{})
        self.assertEqual(r["delta"]["prior_decisions"][0]["status"],"no_change_detected")

    def test_resume_finish_search(self):
        r = self.record({"observations":[dict(self.obs,relation="refute",excerpt="新版支持恢复")]})
        self.assertIn("conflict",r["next"]["issues"])
        self.assertEqual(work(self.name)["revision"],2)
        with self.assertRaises(ValueError):
            self.record({"claims":[{"id":"C2","text":"oops"}]})
        with self.assertRaises(ValueError):
            work(self.name,"finish",self.date,1)
        work(self.name,"finish",self.date,2)
        self.assertEqual(work(self.name)["state"],"archived")
        hits=work(self.name,"search",query="新版支持")["hits"]
        self.assertEqual(hits[0]["as_of"],self.date)
        self.assertFalse(work("other","search",query="新版支持")["hits"])
        self.assertEqual(scout.archive("load",self.name,self.a["as_of"]),self.a)

    def test_rollback(self):
        with self.assertRaises(ValueError):
            self.record({"observations":[self.obs,dict(self.obs,claim="bad")]})
        self.assertEqual(work(self.name),self.b)
        with self.assertRaises(ValueError):
            scout.archive("save", self.name, snapshot=self.b["snapshot"])

    def test_quality(self):
        r=self.record({"claims":[dict(id="C1",min_origins=2)],
                       "observations":[dict(self.obs,content="different text",excerpt="not there")]})
        self.assertEqual(set(r["audit"]["claims"]["C1"]["flags"]),
                         {"quote_mismatch","shared_origin","insufficient_origins"})
        self.assertIn("quote_mismatch", r["next"]["issues"])
        self.assertEqual(r["next"]["decisions"],["D1"])

    def test_rewrite(self):
        r=self.record({"claims":[dict(id="C3",text="新口径")]})
        self.assertEqual(r["audit"]["claims"]["C3"]["state"],"gap")
        self.assertEqual(r["snapshot"]["claims"][2]["metrics"],[])

    def test_new_cycle(self):
        other=work("B","start",self.date,changes={"claims":[{"id":"Q","text":"test"}]})
        self.assertEqual(other["next"]["issues"],["gap"])
        self.assertEqual(plan(other["snapshot"])["next"],other["next"])
        with self.assertRaises(ValueError):
            work("B","start",self.date,changes={"claims":[{"id":"Q","text":"test"}]})
