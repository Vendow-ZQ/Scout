#!/usr/bin/env node

import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";

const [, , inputPath, outputPath] = process.argv;

if (!inputPath || !outputPath) {
  console.error("Usage: node track-startup-competitors/scripts/export_evidence.mjs <analysis.json> <evidence.csv>");
  process.exit(1);
}

const data = JSON.parse(await readFile(inputPath, "utf8"));
if (!Array.isArray(data.evidence)) {
  console.error("Invalid competitor analysis: evidence must be an array");
  process.exit(1);
}

const fields = [
  "id", "competitor_id", "source_type", "source_group", "authority", "url", "captured_at",
  "published_at", "author", "title", "observation", "excerpt", "access_status", "confidence",
  "corroborates", "duplicate_of"
];

const rows = [fields.join(",")];
for (const item of data.evidence) {
  rows.push(fields.map((field) => csv(Array.isArray(item[field]) ? item[field].join("|") : item[field])).join(","));
}

await mkdir(path.dirname(path.resolve(outputPath)), { recursive: true });
await writeFile(outputPath, `${rows.join("\n")}\n`, "utf8");
console.log(`Competitor evidence ledger created: ${path.resolve(outputPath)}`);

function csv(value) {
  const text = String(value ?? "");
  return `"${text.replaceAll('"', '""')}"`;
}
