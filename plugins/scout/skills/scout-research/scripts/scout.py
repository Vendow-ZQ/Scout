"""Local research ledger. No network calls or model credentials."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
import json
import math
import os
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
SCOPE = ("definition", "population", "unit", "region", "period_basis")
RECORDS = {
    "sources": ("location", "origin", "observed"),
    "evidence": ("source", "locator", "excerpt"),
    "claims": ("text",),
    "decisions": ("document", "section", "action"),
    "metrics": (*SCOPE, "evidence"),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def string(item, field):
    value = item.get(field)
    require(isinstance(value, str) and value.strip(), f"Missing or empty {field}")
    return value


def day(value):
    require(isinstance(value, str), "Expected ISO date")
    parsed = date.fromisoformat(value)
    require(parsed.isoformat() == value, "Use YYYY-MM-DD")
    return parsed


def number(value):
    require(type(value) in (float, int) and math.isfinite(value), "Expected a finite number")
    return value


def index(snapshot):
    require(isinstance(snapshot, dict), "Expected a JSON object")
    string(snapshot, "project")
    today = day(snapshot.get("as_of"))
    tables = {}
    for table, fields in RECORDS.items():
        rows = snapshot.get(table, [] if table in ("metrics", "decisions") else None)
        require(isinstance(rows, list), f"Missing list {table}")
        items = tables[table] = {}
        for row in rows:
            require(isinstance(row, dict), f"Invalid {table} row")
            key = string(row, "id")
            require(key not in items, f"Duplicate {table} ID {key}")
            for field in fields:
                string(row, field)
            items[key] = row
    for key, s in tables["sources"].items():
        if "content" in s:
            string(s, "content")
        require(day(s["observed"]) <= today, f"{key}: source from the future")
    for key, ev in tables["evidence"].items():
        require(ev["source"] in tables["sources"], f"{key}: unknown source {ev['source']}")
    for key, m in tables["metrics"].items():
        number(m.get("value"))
        require(m["evidence"] in tables["evidence"], f"{key}: unknown metric evidence")
    for key, claim in tables["claims"].items():
        minimum = claim.get("min_origins", 1)
        require(type(minimum) is int and minimum > 0, f"{key}: invalid min_origins")
        if "question" in claim:
            string(claim, "question")
        if "expires" in claim:
            day(claim["expires"])
        links(claim, "support", tables["evidence"])
        links(claim, "refute", tables["evidence"])
        links(claim, "metrics", tables["metrics"])
        require(not set(claim.get("support", [])) & set(claim.get("refute", [])),
                f"{key}: one excerpt cannot be on both sides")
    for d in tables["decisions"].values():
        require(links(d, "depends", tables["claims"]), f"{d['id']}: no decision dependencies")
    return tables


def links(row, name, target):
    values = row.get(name, [])
    require(isinstance(values, list), f"{row['id']}: {name} must be a list")
    for v in values:
        require(isinstance(v, str) and v in target, f"{row['id']}: unknown {name} ID {v}")
    require(len(set(values)) == len(values), f"{row['id']}: duplicate {name}")
    return values


def evidence_key(tables, key):
    """A refresh of the same excerpt at the same location isn't new evidence."""
    ev = tables["evidence"][key]
    src = tables["sources"][ev["source"]]
    return (src["origin"], src["location"], ev["locator"], " ".join(ev["excerpt"].split()))


def audit(snapshot):
    """Classify supplied relations. Never infer that a quote entails a claim."""
    t = index(snapshot)
    states = {}
    locations = Counter(s["location"] for s in t["sources"].values())
    quotes = {}
    for eid, ev in t["evidence"].items():
        content = t["sources"][ev["source"]].get("content")
        quotes[eid] = ("unchecked" if content is None else
                       "matched" if " ".join(ev["excerpt"].split()) in " ".join(content.split()) else "mismatch")
    for key, c in t["claims"].items():
        yes, no = c.get("support", []), c.get("refute", [])
        state = ("conflict" if yes and no else "support_recorded" if yes else
                 "refutation_recorded" if no else "gap")
        origins = {t["sources"][t["evidence"][e]["source"]]["origin"] for e in yes}
        stale = "expires" in c and day(c["expires"]) < day(snapshot["as_of"])
        ids = yes + no + [t["metrics"][m]["evidence"] for m in c.get("metrics", [])]
        flags = []
        if state != "support_recorded":
            flags.append(state)
        if stale:
            flags.append("expired")
        if yes and len(origins) < c.get("min_origins", 1):
            flags.append("insufficient_origins")
        if any(quotes[i] == "mismatch" for i in ids):
            flags.append("quote_mismatch")
        if len(yes) > len(origins):
            flags.append("shared_origin")
        states[key] = dict(state=state, expired=stale, supporting_origins=sorted(origins), flags=flags,
                           unchecked=sorted({i for i in ids if quotes[i] == "unchecked"}))
    review = [k for k, x in states.items() if x["flags"]]
    return {"claims": states, "quotes": quotes, "review": review, "source_rows": len(t["sources"]),
            "distinct_locations": len(locations),
            "repeated_locations": sorted(k for k, n in locations.items() if n > 1),
            "linked_claims": sum(s["state"] != "gap" for s in states.values()),
            "total_claims": len(states), "semantic_verification": "not_performed"}


def diff(before, after):
    left, right = index(before), index(after)
    require(before["project"] == after["project"], "Project mismatch")
    require(day(before["as_of"]) < day(after["as_of"]), "Dates must increase")
    a, b = audit(before), audit(after)
    changed = {}
    for key, old in left["metrics"].items():
        new = right["metrics"].get(key)
        if not new:
            changed[key] = {"kind": "coverage_gap"}
            continue
        fields = [f for f in SCOPE if old[f] != new[f]]
        if fields:
            changed[key] = {"kind": "not_comparable", "fields": fields}
        elif old["value"] != new["value"]:
            changed[key] = {"kind": "value", "before": old["value"], "after": new["value"]}
        elif evidence_key(left, old["evidence"]) != evidence_key(right, new["evidence"]):
            changed[key] = {"kind": "evidence_changed"}
    for key in right["metrics"].keys() - left["metrics"].keys():
        changed[key] = {"kind": "new_observation"}
    # Immutable IDs protect prior versions from silent in-place edits.
    for table in ("sources", "evidence"):
        for key in left[table].keys() & right[table].keys():
            require(left[table][key] == right[table][key], f"{table}/{key} changed: mint a new ID")
    affected = {}
    for key, old in left["claims"].items():
        new = right["claims"].get(key)
        if not new:
            affected[key] = ["coverage_gap"]
            continue
        reasons = [f"metric:{m}" for m in old.get("metrics", []) if m in changed]
        if old["text"] != new["text"]:
            reasons.append("statement_changed")
        for field in ("support", "refute", "metrics"):
            def identities(t, claim):
                values = claim.get(field, [])
                return set(values) if field == "metrics" else {evidence_key(t, v) for v in values}
            if identities(left, old) != identities(right, new):
                reasons.append(field + "_changed")
        if a["claims"][key]["expired"] != b["claims"][key]["expired"]:
            reasons.append("freshness_changed")
        if key in b["review"]:
            reasons.append("needs_review")
        if reasons:
            affected[key] = reasons
    impacts = []
    for key, d in left["decisions"].items():
        relevant = [c for c in d["depends"] if c in affected]
        current = right["decisions"].get(key)
        status = "review" if relevant or d != current else "no_change_detected"
        impacts.append(dict(id=key, document=d["document"], section=d["section"],
                            affected=relevant, status=status, record_changed=d != current))
    return {"metric_changes": changed, "claim_review": affected, "prior_decisions": impacts,
            "new_claims": sorted(right["claims"].keys() - left["claims"].keys()),
            "current_review": b["review"]}


def size_market(customers, adoption_rate, paid_seats, annual_net_price, supplier_sales, coverage):
    """Compare independent demand and supply estimates in one annual currency."""
    for x in (customers, adoption_rate, paid_seats, annual_net_price, supplier_sales, coverage):
        require(number(x) >= 0, "Negative input")
    require(adoption_rate <= 1 and 0 < coverage <= 1, "Use rates in [0,1], coverage > 0")
    demand = number(customers * adoption_rate * paid_seats * annual_net_price)
    supply = number(supplier_sales / coverage)
    return dict(demand=demand, supply=supply, difference=demand-supply)


def report(snapshot):
    t = index(snapshot)
    checked = audit(snapshot)
    lines = [f"# {snapshot['project']} · {snapshot['as_of']}", "", "## 登记的决策摘要（不代表本期建议）"]
    for d in t["decisions"].values():
        pending = set(d["depends"]).intersection(checked["review"])
        label = "待复核 " + ", ".join(sorted(pending)) if pending else "仍需语义核查"
        lines.append(f"- **{label}** · {d['document']} §{d['section']} · {d['action']} ({', '.join(d['depends'])})")
    lines += ["", "## 主张与证据", "", "状态仅反映登记的关系。请独立核对原文、口径和时效。"]
    for k, c in t["claims"].items():
        s = checked["claims"][k]
        lines += ["", f"### {k} · {c['text']}", s["state"] + (" · 已过复核期" if s["expired"] else "")]
        if s["flags"]:
            lines.append("- 待核查原因：" + ", ".join(s["flags"]))
        if s["unchecked"]:
            lines.append("- 未提供原文供匹配：" + ", ".join(s["unchecked"]))
        for side in ("support", "refute"):
            for eid in c.get(side, []):
                e = t["evidence"][eid]
                src = t["sources"][e["source"]]
                lines.append(f"- {side} [{eid}] {e['excerpt']} — {src['location']} · {e['locator']} ({src['observed']})")
        for mid in c.get("metrics", []):
            m = t["metrics"][mid]
            evidence = t["evidence"][m["evidence"]]
            source = t["sources"][evidence["source"]]
            lines.append(f"- {mid} = {m['value']} · " + " / ".join(m[f] for f in SCOPE) + f" [{m['evidence']}]")
            lines.append(f"  - {evidence['excerpt']} — {source['location']} · {evidence['locator']} ({source['observed']})")
    lines += ["", "## 复核清单", ", ".join(checked["review"]) or "无结构性缺口提示"]
    return "\n".join(lines)


def archive(action, project, as_of=None, snapshot=None):
    """Opt in via a host-set file, never accept a filesystem path from MCP."""
    filename = os.environ.get("SCOUT_DB")
    require(filename and Path(filename).is_absolute(), "Set SCOUT_DB to an absolute SQLite file first")
    with sqlite3.connect(filename) as db:
        db.execute("CREATE TABLE IF NOT EXISTS history(project TEXT, as_of TEXT, body TEXT, PRIMARY KEY(project,as_of))")
        if action == "save":
            db.execute("BEGIN IMMEDIATE")
            exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='drafts'").fetchone()
            if exists and db.execute("SELECT 1 FROM drafts WHERE project=?", (project,)).fetchone():
                raise ValueError("Finish the active draft before saving history")
            index(snapshot)
            require(project == snapshot["project"], "Project mismatch")
            db.execute("INSERT INTO history VALUES(?,?,?)", (project, snapshot["as_of"], json.dumps(snapshot)))
            return {"saved": snapshot["as_of"]}
        if action == "list":
            return [r[0] for r in db.execute("SELECT as_of FROM history WHERE project=? ORDER BY as_of", (project,))]
        require(action == "load", "Unknown archive action")
        row = db.execute("SELECT body FROM history WHERE project=? AND as_of=?", (project, as_of)).fetchone()
        require(row, "Unknown snapshot")
        return json.loads(row[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="op", required=True)
    for op in ("audit", "diff", "report", "size", "save", "work", "plan"):
        sub = commands.add_parser(op)
        sub.add_argument("input", type=Path)
        if op == "diff":
            sub.add_argument("next", type=Path)
    for op in ("list", "load"):
        sub = commands.add_parser(op)
        sub.add_argument("project")
        if op == "load":
            sub.add_argument("as_of")
    args = parser.parse_args()
    if args.op in ("list", "load"):
        result = archive(args.op, args.project, getattr(args, "as_of", None))
    else:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if args.op in ("work", "plan"):
            import research
            result = research.work(**data) if args.op == "work" else research.plan(data)
        elif args.op == "diff":
            result = diff(data, json.loads(args.next.read_text(encoding="utf-8")))
        elif args.op == "size":
            result = size_market(**data)
        elif args.op == "save":
            index(data)
            result = archive("save", data["project"], snapshot=data)
        else:
            result = {"report": report, "audit": audit}[args.op](data)
    print(result if isinstance(result, str) else json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (TypeError, KeyError, ValueError, OSError, sqlite3.Error, OverflowError) as exc:
        sys.exit(f"scout: {exc}")
