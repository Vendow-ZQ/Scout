"""Question queue, append-only evidence and resumable work for Scout."""
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3

from scout import audit, day, diff, evidence_key, index, require, string

ACTIONS = {
    "quote_mismatch": "回到原文核对摘录和定位，错误摘录用新 ID 更正",
    "conflict": "分开适用范围与时间，找能区分两种解释的一手材料",
    "refutation_recorded": "核实反例，并修订或撤回原判断",
    "expired": "复查现行版本，确认后更新有效期",
    "gap": "查找可定位的原始资料，找不到则保留缺口",
    "insufficient_origins": "补充独立来源，转引报道不能重复计数",
    "shared_origin": "检查重复来源，区分同一来源的多条观察",
    "changed": "核对前后差异及其是否影响旧决策",
    "unchecked": "独立复读原始来源，当前缺少可匹配的原文",
}


def plan(snapshot, previous=None):
    t = index(snapshot)
    result = audit(snapshot)
    delta = diff(previous, snapshot) if previous else None
    queue = []
    for key, state in result["claims"].items():
        c = t["claims"][key]
        issues = list(state["flags"])
        if delta and key in delta["claim_review"]:
            issues.append("changed")
        if state["unchecked"]:
            issues.append("unchecked")
        if not issues:
            continue
        decisions = [d["id"] for d in t["decisions"].values() if key in d["depends"]]
        queue.append(dict(claim=key, question=c.get("question", c["text"]), decisions=decisions,
                          issues=issues, actions=[ACTIONS[f] for f in ACTIONS if f in issues]))
    queue.sort(key=lambda x: (not bool(x["decisions"]), min(list(ACTIONS).index(i) for i in x["issues"]),
                              -len(x["decisions"]), x["claim"]))
    return {"next": queue[0] if queue else None, "queue": queue, "audit": result, "delta": delta}


def intern(rows, prefix, record):
    for row in rows:
        if {k:v for k,v in row.items() if k != "id"} == record:
            return row["id"]
    key = prefix + sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()[:16]
    rows.append(dict(record, id=key))
    return key


def apply(snapshot, changes):
    require(isinstance(changes, dict) and changes, "Expected changes")
    require(set(changes) <= {"claims", "decisions", "observations", "metrics"}, "Unknown change type")
    for table in ("claims", "decisions", "metrics"):
        rows = snapshot.setdefault(table, [])
        items = changes.get(table, [])
        require(isinstance(items, list), f"Invalid {table}")
        seen = set()
        for patch in items:
            require(isinstance(patch, dict), "Expected object")
            key = string(patch, "id")
            require(key not in seen, f"Duplicate change {key}")
            seen.add(key)
            old = next((v for v in rows if v["id"] == key), None)
            if old is None:
                rows.append(patch)
            else:
                if table == "claims" and patch.get("text", old["text"]) != old["text"]:
                    # Never carry evidence over to a rewritten statement implicitly.
                    old.update(support=[], refute=[], metrics=[])
                old.update(patch)
    added = []
    observations = changes.get("observations", [])
    require(isinstance(observations, list), "Expected observations list")
    for obs in observations:
        require(isinstance(obs, dict), "Expected observation object")
        claim = next((c for c in snapshot["claims"] if c["id"] == obs.get("claim")), None)
        require(claim is not None, "Unknown claim")
        side = obs.get("relation")
        require(side in ("support", "refute"), "Expected support or refute")
        source = {f:string(obs, f) for f in ("location", "origin", "observed")}
        if "content" in obs:
            source["content"] = string(obs, "content")
        sid = intern(snapshot["sources"], "S-", source)
        ev = dict(source=sid, locator=string(obs,"locator"), excerpt=string(obs,"excerpt"))
        eid = intern(snapshot["evidence"], "E-", ev)
        links = claim.setdefault(side, [])
        require(isinstance(links, list), "Expected evidence ID list")
        # Refresh the active link without multiplying identical extracts.
        t = index(snapshot)
        links[:] = [k for k in links if evidence_key(t, k) != evidence_key(t, eid)]
        links.append(eid)
        added.append({"source":sid, "evidence":eid, "claim":claim["id"]})
    index(snapshot)
    return added


def work(project, action="resume", as_of=None, revision=None, changes=None, query=None):
    """Serialize updates. A stale caller cannot save over another session."""
    require(isinstance(project, str) and project.strip(), "Expected project")
    require(action in ("start","resume","record","finish","search"), "Unknown action")
    require(changes is None or action in ("start","record"), "Only start or record can apply changes")
    filename = os.environ.get("SCOUT_DB")
    require(filename and Path(filename).is_absolute(), "Set SCOUT_DB to an absolute SQLite file first")
    with closing(sqlite3.connect(filename)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS history(project TEXT, as_of TEXT, body TEXT, PRIMARY KEY(project,as_of))")
        db.execute("CREATE TABLE IF NOT EXISTS drafts(project TEXT PRIMARY KEY, revision INTEGER, body TEXT, base TEXT)")
        row = db.execute("SELECT revision,body,base FROM drafts WHERE project=?", (project,)).fetchone()
        last = db.execute("SELECT as_of,body FROM history WHERE project=? ORDER BY as_of DESC LIMIT 1", (project,)).fetchone()
        if action == "search":
            require(isinstance(query,str) and query.strip(), "Provide a search term")
            hits = []
            for stamp, body in db.execute("SELECT as_of,body FROM history WHERE project=? ORDER BY as_of DESC",(project,)):
                for table, records in index(json.loads(body)).items():
                    for item in records.values():
                        if query.casefold() in json.dumps(item,ensure_ascii=False).casefold():
                            hits.append(dict(as_of=stamp, table=table, id=item["id"]))
                            if len(hits) == 50:
                                return {"hits": hits, "limit":50}
            return {"hits": hits, "limit":50}
        base = last[0] if last else None
        prior = json.loads(last[1]) if last else None
        added = []
        if action == "start":
            require(not row, "Draft exists. Resume first")
            day(as_of)
            require(not base or as_of > base, "Choose a date after latest history")
            data = json.loads(last[1]) if last else dict(project=project, sources=[], evidence=[], claims=[])
            data["as_of"] = as_of
            if changes:
                added = apply(data, changes)
            require(data["claims"], "Provide at least one claim to investigate")
            rev = 1
        elif not row:
            require(action == "resume" and prior, "No draft. Start a research cycle first")
            return {"state":"archived","snapshot":prior,**plan(prior)}
        else:
            rev, raw, previous_date = row
            require(previous_date == base, "History advanced outside this draft")
            data = json.loads(raw)
            if action != "resume":
                require(revision == rev and as_of == data["as_of"], "Stale date or revision. Resume first")
            if action == "record":
                added = apply(data, changes)
                rev += 1
        result = plan(data, prior)
        body = json.dumps(data,ensure_ascii=False,allow_nan=False)
        if action in ("start","record"):
            db.execute("INSERT OR REPLACE INTO drafts VALUES(?,?,?,?)",(project,rev,body,base))
        elif action == "finish":
            db.execute("INSERT INTO history VALUES(?,?,?)",(project,data["as_of"],body))
            db.execute("DELETE FROM drafts WHERE project=?",(project,))
        return dict(state="archived" if action=="finish" else "draft", revision=rev,
                    snapshot=data, added=added, **result)
