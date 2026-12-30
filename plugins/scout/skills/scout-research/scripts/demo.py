"""Run an isolated, fictional two-period study without API keys or persisted data."""
import os
from pathlib import Path
import tempfile

from research import work


def demo():
    project = "Atlas (fictional)"
    may, june = "2026-05-01", "2026-06-01"
    first = work(project, "start", may, changes={
        "claims": [{"id":"C1", "question":"竞品 A 免费版能恢复任务吗？", "text":"A 免费版无恢复能力"},
                   {"id":"C2", "text":"试用者发生过中断返工"}],
        "decisions": [{"id":f"D{i}", "section":str(i), "document":"PRD",
                       "action":a, "depends":[f"C{i}"]} for i,a in enumerate(["宣传独家","保留实验"],1)]
    })
    print("先查", first["next"]["question"])

    def observation(cid, text, when, relation="support"):
        return dict(claim=cid, relation=relation, location="https://example.org/"+cid,
                    origin="A" if cid=="C1" else "体验记录", locator="第 1 行",
                    observed=when, content=text, excerpt=text)

    work(project, "record", may, 1, {"observations":[
        observation("C1","免费套餐不含任务恢复。",may),
        observation("C2","中断后需要从头再做。",may)]})
    draft = work(project)
    print("恢复草稿",draft["revision"],"待查",len(draft["queue"]))
    work(project,"finish",may,draft["revision"])
    inherited = work(project,"start",june)
    print("沿用上期主张",len(inherited["snapshot"]["claims"]))
    result = work(project,"record",june,1,{"observations":[
        observation("C1","免费套餐现已开放恢复。",june,"refute")]})
    print("新旧材料",result["audit"]["claims"]["C1"]["state"])
    for d in result["delta"]["prior_decisions"]:
        print(d["document"],"§"+d["section"],d["status"])
    print("复核动作",result["next"]["actions"][0])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["SCOUT_DB"] = str(Path(tmp)/"demo.sqlite")
        demo()
