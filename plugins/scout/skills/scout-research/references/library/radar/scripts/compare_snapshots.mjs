#!/usr/bin/env node

import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";

const [, , previousPath, currentPath, outputPath] = process.argv;

if (!previousPath || !currentPath || !outputPath) {
  console.error("Usage: node track-startup-competitors/scripts/compare_snapshots.mjs <previous.json> <current.json> <changes.json>");
  process.exit(1);
}

const previous = JSON.parse(await readFile(previousPath, "utf8"));
const current = JSON.parse(await readFile(currentPath, "utf8"));
validateSnapshot(previous, "previous");
validateSnapshot(current, "current");

if (previous.meta.watchlist_id !== current.meta.watchlist_id) {
  fail(`watchlist mismatch: ${previous.meta.watchlist_id} !== ${current.meta.watchlist_id}`);
}
if (new Date(previous.meta.captured_at) >= new Date(current.meta.captured_at)) {
  fail("current snapshot must be newer than previous snapshot");
}

const result = compare(previous, current);
await mkdir(path.dirname(path.resolve(outputPath)), { recursive: true });
await writeFile(outputPath, `${JSON.stringify(result, null, 2)}\n`, "utf8");
console.log(`Competitor snapshot comparison created: ${path.resolve(outputPath)} (${result.changes.length} changes)`);

function compare(oldSnapshot, newSnapshot) {
  const oldCompetitors = new Map(oldSnapshot.competitors.map((item) => [item.id, item]));
  const newCompetitors = new Map(newSnapshot.competitors.map((item) => [item.id, item]));
  const competitorIds = [...new Set([...oldCompetitors.keys(), ...newCompetitors.keys()])].sort();
  const changes = [];

  for (const competitorId of competitorIds) {
    const oldCompetitor = oldCompetitors.get(competitorId);
    const newCompetitor = newCompetitors.get(competitorId);

    if (!oldCompetitor) {
      changes.push(entityChange("competitor_added", null, newCompetitor, newSnapshot));
      continue;
    }
    if (!newCompetitor) {
      changes.push(entityChange("competitor_removed", oldCompetitor, null, oldSnapshot));
      continue;
    }

    const oldSignals = new Map(oldCompetitor.signals.map((item) => [item.key, item]));
    const newSignals = new Map(newCompetitor.signals.map((item) => [item.key, item]));
    const keys = [...new Set([...oldSignals.keys(), ...newSignals.keys()])].sort();

    for (const key of keys) {
      const before = oldSignals.get(key);
      const after = newSignals.get(key);
      if (before && after && equivalent(before.normalized_value, after.normalized_value)) continue;

      let changeType = "modified";
      if (!before) {
        changeType = comparableCoverage(oldSnapshot, competitorId, after.source_group) ? "added" : "newly_observed";
      } else if (!after) {
        changeType = comparableCoverage(newSnapshot, competitorId, before.source_group) ? "removed" : "coverage_gap";
      }

      changes.push({
        id: "",
        competitor_id: competitorId,
        competitor_name: newCompetitor.name || oldCompetitor.name,
        signal_key: key,
        category: after?.category || before?.category || "other",
        source_group: after?.source_group || before?.source_group || "unknown",
        change_type: changeType,
        label: after?.label || before?.label || key,
        before: signalState(before),
        after: signalState(after),
        confidence: lowerConfidence(before?.confidence, after?.confidence),
        previous_snapshot: oldSnapshot.meta.captured_at,
        current_snapshot: newSnapshot.meta.captured_at
      });
    }
  }

  changes.forEach((change, index) => { change.id = `D-${String(index + 1).padStart(3, "0")}`; });
  return {
    meta: {
      schema_version: "1.0",
      watchlist_id: newSnapshot.meta.watchlist_id,
      previous_snapshot: oldSnapshot.meta.captured_at,
      current_snapshot: newSnapshot.meta.captured_at,
      generated_at: new Date().toISOString(),
      language: "en"
    },
    summary: summarize(changes),
    changes
  };
}

function validateSnapshot(snapshot, label) {
  const errors = [];
  if (!snapshot?.meta?.schema_version) errors.push("meta.schema_version is required");
  if (!snapshot?.meta?.watchlist_id) errors.push("meta.watchlist_id is required");
  if (!validDate(snapshot?.meta?.captured_at)) errors.push("meta.captured_at must be an ISO date");
  if (snapshot?.meta?.language !== "en") errors.push("meta.language must be en");
  if (!Array.isArray(snapshot?.competitors)) errors.push("competitors must be an array");
  if (!Array.isArray(snapshot?.evidence)) errors.push("evidence must be an array");
  if (!Array.isArray(snapshot?.coverage)) errors.push("coverage must be an array");

  const evidenceIds = new Set();
  for (const [index, item] of (snapshot?.evidence || []).entries()) {
    if (!item.id) errors.push(`evidence[${index}].id is required`);
    if (evidenceIds.has(item.id)) errors.push(`duplicate evidence id: ${item.id}`);
    evidenceIds.add(item.id);
    if (!item.competitor_id) errors.push(`evidence[${index}].competitor_id is required`);
    if (!item.source_type) errors.push(`evidence[${index}].source_type is required`);
    if (!item.authority) errors.push(`evidence[${index}].authority is required`);
    if (!item.url) errors.push(`evidence[${index}].url is required`);
    if (!validDate(item.captured_at)) errors.push(`evidence[${index}].captured_at must be an ISO date`);
  }

  const competitorIds = new Set();
  for (const [index, competitor] of (snapshot?.competitors || []).entries()) {
    if (!competitor.id) errors.push(`competitors[${index}].id is required`);
    if (competitorIds.has(competitor.id)) errors.push(`duplicate competitor id: ${competitor.id}`);
    competitorIds.add(competitor.id);
    if (!Array.isArray(competitor.signals)) errors.push(`competitors[${index}].signals must be an array`);
    const keys = new Set();
    for (const signal of competitor.signals || []) {
      if (!signal.key) errors.push(`competitor ${competitor.id} has a signal without a key`);
      if (keys.has(signal.key)) errors.push(`competitor ${competitor.id} has duplicate signal key: ${signal.key}`);
      keys.add(signal.key);
      if (!signal.source_group) errors.push(`signal ${competitor.id}/${signal.key} needs source_group`);
      for (const ref of asArray(signal.evidence_ids)) {
        if (!evidenceIds.has(ref)) errors.push(`signal ${competitor.id}/${signal.key} references unknown evidence: ${ref}`);
      }
    }
  }

  for (const item of snapshot?.evidence || []) {
    if (!competitorIds.has(item.competitor_id)) errors.push(`evidence ${item.id} references unknown competitor: ${item.competitor_id}`);
  }

  if (errors.length) fail(`invalid ${label} snapshot:\n- ${errors.join("\n- ")}`);
}

function comparableCoverage(snapshot, competitorId, sourceGroup) {
  if (!sourceGroup || sourceGroup === "unknown") return false;
  const record = snapshot.coverage.find((item) => item.competitor_id === competitorId && item.source_group === sourceGroup);
  return ["available", "partial"].includes(record?.status);
}

function entityChange(type, before, after, snapshot) {
  const item = after || before;
  return {
    id: "",
    competitor_id: item.id,
    competitor_name: item.name,
    signal_key: "entity:watchlist-membership",
    category: "watchlist",
    source_group: "watchlist",
    change_type: type,
    label: "Watchlist membership",
    before: before ? { normalized_value: true, display_value: "Tracked", evidence_ids: [] } : null,
    after: after ? { normalized_value: true, display_value: "Tracked", evidence_ids: [] } : null,
    confidence: "high",
    snapshot: snapshot.meta.captured_at
  };
}

function signalState(signal) {
  if (!signal) return null;
  return {
    normalized_value: signal.normalized_value,
    display_value: signal.display_value ?? String(signal.normalized_value ?? "unknown"),
    evidence_ids: asArray(signal.evidence_ids)
  };
}

function lowerConfidence(a = "high", b = "high") {
  const order = ["insufficient", "low", "medium", "high"];
  return order[Math.min(Math.max(order.indexOf(a), 0), Math.max(order.indexOf(b), 0))];
}

function summarize(changes) {
  const byType = Object.fromEntries([...new Set(changes.map((item) => item.change_type))].sort().map((type) => [type, changes.filter((item) => item.change_type === type).length]));
  const byCompetitor = Object.fromEntries([...new Set(changes.map((item) => item.competitor_id))].sort().map((id) => [id, changes.filter((item) => item.competitor_id === id).length]));
  return { total: changes.length, by_type: byType, by_competitor: byCompetitor };
}

function equivalent(a, b) {
  return canonical(a) === canonical(b);
}

function canonical(value) {
  if (Array.isArray(value)) return `[${value.map(canonical).sort().join(",")}]`;
  if (value && typeof value === "object") return `{${Object.keys(value).sort().map((key) => `${JSON.stringify(key)}:${canonical(value[key])}`).join(",")}}`;
  return JSON.stringify(value);
}

function validDate(value) {
  return typeof value === "string" && !Number.isNaN(Date.parse(value));
}

function asArray(value) {
  return Array.isArray(value) ? value : [];
}

function fail(message) {
  console.error(message);
  process.exit(1);
}
