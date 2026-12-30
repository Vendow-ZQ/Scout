import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]/"plugins/scout/skills/scout-research"


class MCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_protocol(self):
        with tempfile.TemporaryDirectory() as folder:
            args = [str(ROOT/"scripts/server.py")]
            if os.getenv("SCOUT_TEST_UV"):
                args = ["run","--offline","--no-project","--script",*args]
            proc = StdioServerParameters(command="uv" if len(args)>1 else sys.executable,args=args,
                env={**os.environ,"SCOUT_DB":str(Path(folder)/"history.sqlite")})
            async with stdio_client(proc) as streams, ClientSession(*streams) as session:
                await session.initialize()
                available = {tool.name for tool in (await session.list_tools()).tools}
                async def call(name, **kwargs):
                    available.discard(name)
                    result = await session.call_tool(name,kwargs)
                    self.assertFalse(result.isError,result)
                    return result
                plan = await call("scout_team",question="AI 行业趋势",budget=12)
                self.assertEqual(plan.structuredContent["profile"],"ai")
                audit = await call("scout_coverage",question="AI 行业趋势",budget=12,records=[],spent=12)
                self.assertEqual(audit.structuredContent["next"],"stop")
                sample = dict(axis="业务",branch="buyers",claim="投入增",url="https://a.example",origin="A",period="2026",locator="p1",stance="support")
                checkpoint = await call("scout_coverage",question="AI 行业趋势",records=[sample],spent=6)
                self.assertIn("review_prompt",checkpoint.structuredContent)
                follow = await call("scout_coverage",question="AI 行业趋势",records=[sample,dict(sample,claim="利润降",origin="B",url="https://b.example")],spent=10,prior_spent=6,prior_rows=1,round_index=1,prior_claims={"业务":"扩张"},assessment="业务|分化|weakened|2|利润降")
                self.assertEqual(follow.structuredContent["gain"]["changed"],["业务"])
                await call("scout_guides", search="industry")
                self.assertTrue((await session.call_tool("scout_read",{"guide":"../secret"})).isError)
                a,b = [json.loads((ROOT/"assets"/f"{key}.json").read_text()) for key in ("baseline","followup")]
                result = await call("scout_read",guide="baseline",limit=8000)
                self.assertEqual(json.loads(result.structuredContent["content"]),a)
                self.assertEqual((await call("scout_audit",snapshot=b)).structuredContent["review"],["C1","C3"])
                self.assertIn("M1",(await call("scout_diff",before=a,after=b)).structuredContent["metric_changes"])
                await call("scout_report",snapshot=a)
                await call("scout_size",**json.loads((ROOT/"assets/size.json").read_text()))
                await call("scout_history",action="save",project=a["project"],snapshot=a)
                r = await call("scout_history",action="load",project=a["project"],as_of=a["as_of"])
                self.assertEqual(r.structuredContent["result"],a)
                await call("scout_plan",snapshot=b,previous=a)
                await call("scout_work",project=a["project"],action="start",as_of=b["as_of"])
                r = await call("scout_work",project=a["project"],action="record",as_of=b["as_of"],
                               revision=1,changes={"claims":[{"id":"C4","text":"new"}]})
                self.assertIn("C4", r.structuredContent["audit"]["review"])
                self.assertFalse(available,available)
