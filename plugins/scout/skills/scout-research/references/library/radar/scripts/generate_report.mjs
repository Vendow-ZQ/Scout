#!/usr/bin/env node

import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";

const [, , inputPath, outputPath] = process.argv;

if (!inputPath || !outputPath) {
  console.error("Usage: node track-startup-competitors/scripts/generate_report.mjs <analysis.json> <report.html>");
  process.exit(1);
}

const data = JSON.parse(await readFile(inputPath, "utf8"));
validate(data);
const html = renderReport(data);
await mkdir(path.dirname(path.resolve(outputPath)), { recursive: true });
await writeFile(outputPath, html, "utf8");
console.log(`Competitor Change Map created: ${path.resolve(outputPath)}`);

function validate(data) {
  const errors = [];
  if (!data || typeof data !== "object") errors.push("root must be an object");
  if (!data?.meta?.startup) errors.push("meta.startup is required");
  if (!data?.meta?.title) errors.push("meta.title is required");
  if (data?.meta?.language !== "en") errors.push("meta.language must be en");
  if (!data?.meta?.mode) errors.push("meta.mode is required");
  if (!data?.meta?.generated_at) errors.push("meta.generated_at is required");
  for (const field of ["coverage", "competitors", "changes", "evidence"]) {
    if (!Array.isArray(data?.[field])) errors.push(`${field} must be an array`);
  }

  const competitorIds = new Set();
  for (const [index, item] of (data?.competitors || []).entries()) {
    if (!item.id) errors.push(`competitors[${index}].id is required`);
    if (competitorIds.has(item.id)) errors.push(`duplicate competitor id: ${item.id}`);
    competitorIds.add(item.id);
    if (!item.name) errors.push(`competitors[${index}].name is required`);
  }

  const evidenceIds = new Set();
  for (const [index, item] of (data?.evidence || []).entries()) {
    if (!item.id) errors.push(`evidence[${index}].id is required`);
    if (evidenceIds.has(item.id)) errors.push(`duplicate evidence id: ${item.id}`);
    evidenceIds.add(item.id);
    if (!competitorIds.has(item.competitor_id)) errors.push(`evidence ${item.id} references unknown competitor: ${item.competitor_id}`);
    if (!item.source_type) errors.push(`evidence[${index}].source_type is required`);
    if (!item.authority) errors.push(`evidence[${index}].authority is required`);
    if (!safeUrl(item.url)) errors.push(`evidence[${index}].url must be http or https`);
    if (!item.observation) errors.push(`evidence[${index}].observation is required`);
    if (item.source_type === "search_snippet" && item.authority !== "discovery_only") errors.push(`evidence ${item.id} search snippets must be discovery_only`);
  }

  const changeIds = new Set();
  for (const [index, item] of (data?.changes || []).entries()) {
    if (!item.id) errors.push(`changes[${index}].id is required`);
    if (changeIds.has(item.id)) errors.push(`duplicate change id: ${item.id}`);
    changeIds.add(item.id);
    if (!competitorIds.has(item.competitor_id)) errors.push(`change ${item.id} references unknown competitor: ${item.competitor_id}`);
    if (!asArray(item.evidence_ids).length) errors.push(`change ${item.id} requires evidence_ids`);
    if (["modified", "removed"].includes(item.change_type)) {
      if (!asArray(item.old_evidence_ids).length || !asArray(item.new_evidence_ids).length) errors.push(`change ${item.id} requires old and new evidence for ${item.change_type}`);
    }
  }

  const refs = [];
  for (const change of data?.changes || []) refs.push(...asArray(change.evidence_ids), ...asArray(change.old_evidence_ids), ...asArray(change.new_evidence_ids), ...asArray(change.counter_evidence_ids));
  for (const theme of data?.themes || []) refs.push(...asArray(theme.evidence_ids));
  for (const item of data?.uncertainties || []) refs.push(...asArray(item.evidence_ids));
  for (const ref of refs) if (!evidenceIds.has(ref)) errors.push(`unknown evidence reference: ${ref}`);

  for (const theme of data?.themes || []) {
    for (const id of asArray(theme.competitor_ids)) if (!competitorIds.has(id)) errors.push(`theme ${theme.id} references unknown competitor: ${id}`);
    for (const id of asArray(theme.change_ids)) if (!changeIds.has(id)) errors.push(`theme ${theme.id} references unknown change: ${id}`);
  }

  if (errors.length) {
    console.error(`Invalid competitor analysis:\n- ${errors.join("\n- ")}`);
    process.exit(1);
  }
}

function renderReport(data) {
  const {
    meta, verdict = {}, coverage = [], competitors = [], changes = [], themes = [], actions = {},
    uncertainties = [], evidence = [], methodology = {}
  } = data;
  const competitorById = new Map(competitors.map((item) => [item.id, item]));
  const categories = unique(changes.map((item) => item.category).filter(Boolean)).sort();
  const impacts = unique(changes.map((item) => item.impact).filter(Boolean)).sort();
  const confidences = unique(changes.map((item) => item.confidence).filter(Boolean)).sort();
  const sourceTypes = unique(evidence.map((item) => item.source_type).filter(Boolean)).sort();
  const sourceGroups = unique(evidence.map((item) => item.source_group).filter(Boolean)).sort();
  const strongest = [...changes].sort((a, b) => Number(b.impact_score || 0) - Number(a.impact_score || 0))[0];

  return `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark">
  <title>${esc(meta.title)}</title>
  <style>
    :root{
      --void:#050807;--ink:#dff0d8;--panel:#0c1210;--panel-2:#101a16;--grid:#25362e;
      --acid:#caff45;--aqua:#32e0c4;--orange:#ff7b45;--red:#ff4567;--muted:#819489;
      --paper:#e9f0df;--black:#080b09;--radius:4px;--mono:"SFMono-Regular",Consolas,"Liberation Mono",monospace;
      --sans:Inter,ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
    }
    *{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--void);color:var(--ink);font-family:var(--sans);line-height:1.48;overflow-x:hidden}
    body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:50;opacity:.25;background:repeating-linear-gradient(0deg,transparent,transparent 3px,rgba(202,255,69,.025) 3px,rgba(202,255,69,.025) 4px)}
    a{color:inherit}.skip{position:absolute;left:-999px;top:8px;background:var(--acid);color:var(--black);padding:10px;z-index:100}.skip:focus{left:8px}
    .shell{display:grid;grid-template-columns:238px minmax(0,1fr);min-height:100vh}.side{position:sticky;top:0;height:100vh;border-right:1px solid var(--grid);background:#070b09;padding:24px 18px;z-index:20;display:flex;flex-direction:column;gap:25px}
    .brand{display:grid;grid-template-columns:42px 1fr;gap:11px;align-items:center}.brand-mark{width:42px;height:42px;display:grid;place-items:center;border:1px solid var(--acid);position:relative;font:800 10px var(--mono);color:var(--acid)}.brand-mark::before,.brand-mark::after{content:"";position:absolute;border:1px solid rgba(202,255,69,.35);border-radius:50%}.brand-mark::before{inset:8px}.brand-mark::after{inset:15px;background:var(--acid)}.brand strong{display:block;font-size:13px;line-height:1.05}.brand span{font:9px var(--mono);color:var(--muted);text-transform:uppercase}
    nav{display:grid;gap:2px}nav a{text-decoration:none;color:#7f9187;padding:8px;border-left:2px solid transparent;font:10px var(--mono);text-transform:uppercase;letter-spacing:.08em}nav a:hover,nav a:focus{color:var(--acid);border-left-color:var(--acid);background:#0d1511;outline:none}.side-status{margin-top:auto;border-top:1px solid var(--grid);padding-top:16px;font:9px var(--mono);color:var(--muted)}.live-dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--aqua);box-shadow:0 0 12px var(--aqua);margin-right:7px}
    main{min-width:0}.hero{min-height:92vh;border-bottom:1px solid var(--grid);position:relative;overflow:hidden;background:radial-gradient(circle at 72% 45%,rgba(50,224,196,.1),transparent 32%),linear-gradient(90deg,transparent 49.9%,rgba(202,255,69,.035) 50%,transparent 50.1%)}
    .ticker{height:34px;border-bottom:1px solid var(--grid);display:flex;align-items:center;gap:20px;padding:0 26px;background:var(--acid);color:var(--black);font:10px var(--mono);text-transform:uppercase;white-space:nowrap;overflow:hidden}.hero-grid{min-height:calc(92vh - 34px);display:grid;grid-template-columns:minmax(0,1fr) minmax(360px,.75fr);align-items:center;gap:40px;padding:clamp(44px,7vw,104px)}
    .eyebrow,.label{font:10px var(--mono);letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}.hero h1{margin:16px 0 22px;font-size:clamp(66px,9vw,148px);line-height:.79;letter-spacing:-.075em;text-transform:uppercase}.hero h1 em{display:block;color:var(--acid);font-style:normal}.hero-copy{max-width:670px;font-size:clamp(18px,2vw,27px);border-left:7px solid var(--orange);padding-left:18px;color:#c9d6cd}.hero-note{margin-top:28px;display:flex;gap:9px;flex-wrap:wrap}
    .radar-wrap{display:grid;place-items:center;position:relative;min-width:0}.radar{width:min(100%,520px);aspect-ratio:1;border:1px solid var(--grid);border-radius:50%;position:relative;overflow:hidden;background:radial-gradient(circle,transparent 0 12%,rgba(50,224,196,.05) 12.2% 12.6%,transparent 12.8% 25%,rgba(50,224,196,.08) 25.2% 25.6%,transparent 25.8% 38%,rgba(50,224,196,.1) 38.2% 38.6%,transparent 38.8% 50%),linear-gradient(90deg,transparent 49.8%,var(--grid) 50%,transparent 50.2%),linear-gradient(0deg,transparent 49.8%,var(--grid) 50%,transparent 50.2%)}
    .sweep{position:absolute;width:50%;height:50%;left:50%;top:0;transform-origin:0 100%;background:conic-gradient(from 90deg,rgba(202,255,69,.35),transparent 38deg);animation:sweep 7s linear infinite}.radar-core{position:absolute;inset:48%;background:var(--acid);border-radius:50%;box-shadow:0 0 22px var(--acid)}.blip{position:absolute;width:13px;height:13px;border:2px solid var(--void);border-radius:50%;background:var(--aqua);box-shadow:0 0 0 4px rgba(50,224,196,.14),0 0 16px var(--aqua)}.blip.hot{background:var(--orange);box-shadow:0 0 0 4px rgba(255,123,69,.16),0 0 18px var(--orange)}.blip::after{content:attr(data-label);position:absolute;left:15px;top:-6px;width:110px;font:9px var(--mono);color:var(--ink)}.blip.edge::after{left:auto;right:15px;text-align:right}
    .radar-stamp{position:absolute;right:-12px;bottom:20px;background:var(--paper);color:var(--black);padding:14px 17px;border:2px solid var(--black);transform:rotate(-3deg);font:800 11px var(--mono);text-transform:uppercase;box-shadow:7px 7px 0 var(--orange)}
    @keyframes sweep{to{transform:rotate(360deg)}}
    .metrics{display:grid;grid-template-columns:repeat(4,1fr);border-bottom:1px solid var(--grid)}.metric{padding:22px 26px;border-right:1px solid var(--grid);background:#080d0a}.metric:last-child{border-right:0}.metric strong{display:block;font:800 33px var(--mono);color:var(--acid)}.metric span{font:9px var(--mono);text-transform:uppercase;color:var(--muted)}
    section{padding:clamp(58px,7vw,100px);border-bottom:1px solid var(--grid)}.section-head{display:grid;grid-template-columns:100px 1fr;gap:24px;margin-bottom:42px}.index{font:10px var(--mono);color:var(--aqua)}h2{margin:0;font-size:clamp(43px,5.3vw,82px);line-height:.9;letter-spacing:-.055em;text-transform:uppercase}h3{margin:0;font-size:24px;line-height:1.05;letter-spacing:-.03em}
    .card{background:var(--panel);border:1px solid var(--grid);padding:22px;position:relative}.card::before{content:"";position:absolute;width:9px;height:9px;border-top:1px solid var(--acid);border-left:1px solid var(--acid);left:-1px;top:-1px}.card.acid{background:var(--acid);color:var(--black);border-color:var(--acid)}.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:12px}.span-3{grid-column:span 3}.span-4{grid-column:span 4}.span-6{grid-column:span 6}.span-8{grid-column:span 8}.span-12{grid-column:span 12}.verdict{display:grid;grid-template-columns:1.1fr .9fr;gap:12px}.verdict-main h3{font-size:clamp(34px,4vw,60px);margin:10px 0 22px}.verdict-side{display:grid;gap:12px}.signal-line{border-left:6px solid var(--aqua)}.signal-line.weak{border-color:var(--orange)}.signal-line.danger{border-color:var(--red)}
    .coverage-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}.coverage-table{display:grid;gap:7px}.coverage-row{display:grid;grid-template-columns:150px repeat(5,minmax(70px,1fr));gap:5px;align-items:center;font:9px var(--mono)}.coverage-row.header{color:var(--muted);text-transform:uppercase}.status{min-height:34px;display:grid;place-items:center;border:1px solid var(--grid);text-transform:uppercase}.status.available{background:rgba(50,224,196,.16);color:var(--aqua)}.status.partial{background:rgba(202,255,69,.13);color:var(--acid)}.status.blocked{background:rgba(255,69,103,.13);color:var(--red)}.status.not-found{color:var(--muted)}.coverage-summary{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}.coverage-summary strong{display:block;font:800 28px var(--mono);color:var(--acid)}
    .filters{display:grid;grid-template-columns:1.4fr repeat(3,minmax(135px,.55fr)) auto;gap:7px;margin-bottom:14px;position:sticky;top:0;background:var(--void);z-index:9;padding:12px 0;border-bottom:1px solid var(--grid)}.filters input,.filters select{min-height:44px;width:100%;border:1px solid var(--grid);background:#0a100d;color:var(--ink);padding:9px 11px;font:11px var(--mono);border-radius:0}.filters input:focus,.filters select:focus{outline:2px solid var(--acid);outline-offset:1px}.count{display:grid;place-items:center;min-width:90px;background:var(--acid);color:var(--black);font:800 10px var(--mono)}
    .change-list{display:grid;gap:12px}.change{display:grid;grid-template-columns:160px minmax(0,1fr) 120px;gap:20px;align-items:start}.change.hidden,.evidence-row.hidden{display:none}.change-meta{font:9px var(--mono);text-transform:uppercase;color:var(--muted)}.change-meta strong{display:block;color:var(--aqua);font-size:11px;margin-bottom:8px}.change h3{font-size:31px;margin-bottom:10px}.before-after{display:grid;grid-template-columns:1fr 34px 1fr;gap:8px;align-items:stretch;margin:18px 0}.state{padding:13px;background:#080c0a;border:1px solid var(--grid);font:12px var(--mono)}.state span{display:block;color:var(--muted);font-size:8px;text-transform:uppercase;margin-bottom:6px}.arrow{display:grid;place-items:center;color:var(--acid);font:800 20px var(--mono)}.change-response{border-top:1px solid var(--grid);padding-top:14px;margin-top:14px}.do-not{color:#ff9bad}.impact-score{text-align:right}.impact-score strong{font:900 42px var(--mono);color:var(--acid)}.impact-score span{display:block;font:8px var(--mono);text-transform:uppercase;color:var(--muted)}
    .pill,.evidence-link{display:inline-flex;align-items:center;min-height:26px;padding:4px 8px;border:1px solid var(--grid);font:9px var(--mono);text-transform:uppercase;text-decoration:none;color:var(--ink);background:#080c0a}.pill.high{border-color:var(--orange);color:var(--orange)}.pill.confirmed-change{border-color:var(--aqua);color:var(--aqua)}.evidence-link:hover,.evidence-link:focus{background:var(--acid);color:var(--black);outline:none}.chips{display:flex;gap:6px;flex-wrap:wrap}
    .theme-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.theme h3{font-size:34px;margin:10px 0}.theme .competitors{font:10px var(--mono);color:var(--aqua);text-transform:uppercase}.timeline{margin-top:12px;display:grid}.timeline-item{display:grid;grid-template-columns:130px 20px 1fr;gap:12px;min-height:78px}.timeline-date{font:10px var(--mono);color:var(--muted)}.timeline-rail{position:relative}.timeline-rail::before{content:"";position:absolute;left:9px;top:0;bottom:0;border-left:1px solid var(--grid)}.timeline-rail i{position:absolute;left:4px;top:2px;width:11px;height:11px;background:var(--acid);border-radius:50%;box-shadow:0 0 0 5px rgba(202,255,69,.08)}.timeline-copy{padding-bottom:22px}.timeline-copy strong{display:block}
    .action-board{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.lane{min-height:300px;background:var(--panel);border-top:7px solid var(--muted);padding:18px}.lane.act{border-color:var(--orange)}.lane.investigate{border-color:var(--acid)}.lane.watch{border-color:var(--aqua)}.lane.ignore{border-color:#4c5c53}.lane h3{text-transform:uppercase;margin-bottom:20px}.action-item{border-top:1px solid var(--grid);padding:14px 0}.action-item p{font-size:13px;margin:6px 0}.action-item .do-not{font-size:11px}
    .profiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.profile-name{font-size:36px;margin:8px 0}.movement{font:900 54px var(--mono);color:var(--acid)}.profile dl{display:grid;grid-template-columns:110px 1fr;gap:7px;margin-top:20px;font-size:12px}.profile dt{font:9px var(--mono);text-transform:uppercase;color:var(--muted)}.profile dd{margin:0}
    .uncertainty-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}.uncertainty{border-left:7px solid var(--red)}.uncertainty h3{font-size:29px;margin:9px 0}
    .evidence-filters{grid-template-columns:1.4fr repeat(2,minmax(140px,.6fr)) auto}.ledger{display:grid;gap:7px}.evidence-row{display:grid;grid-template-columns:74px 1.5fr .8fr .7fr .7fr;gap:12px;align-items:start;border:1px solid var(--grid);background:var(--panel);padding:15px}.evidence-row:target{outline:5px solid var(--acid);scroll-margin-top:88px}.evidence-id{font:800 10px var(--mono);color:var(--acid)}.observation{font-size:14px}.excerpt{margin-top:8px;color:#aebdb3;font-style:italic}.evidence-meta{font:9px var(--mono);color:var(--muted)}.source-link{overflow-wrap:anywhere;color:var(--aqua)}
    .method-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.method-step strong{display:block;font:800 30px var(--mono);color:var(--acid);margin-bottom:12px}footer{padding:35px clamp(24px,7vw,100px);font:9px var(--mono);color:var(--muted)}
    @media(max-width:1200px){.shell{grid-template-columns:200px minmax(0,1fr)}.hero-grid{grid-template-columns:1fr}.radar{width:min(70vw,470px)}.profiles{grid-template-columns:1fr 1fr}.change{grid-template-columns:130px 1fr}.impact-score{grid-column:2}.coverage-grid{grid-template-columns:1fr}}
    @media(max-width:880px){.shell{display:block}.side{position:relative;height:auto;border-right:0;border-bottom:1px solid var(--grid)}nav{display:none}.side-status{margin-top:0}.metrics{grid-template-columns:repeat(2,1fr)}.metric:nth-child(2){border-right:0}.verdict,.theme-grid,.uncertainty-grid{grid-template-columns:1fr}.action-board{grid-template-columns:1fr 1fr}.filters{position:relative;grid-template-columns:1fr 1fr}.profiles{grid-template-columns:1fr}.coverage-row{grid-template-columns:110px repeat(5,minmax(58px,1fr));overflow-x:auto}.method-grid{grid-template-columns:1fr}}
    @media(max-width:600px){.hero-grid,section{padding:38px 19px}.hero h1{font-size:58px}.radar{width:88vw}.metrics{grid-template-columns:1fr}.metric{border-right:0;border-bottom:1px solid var(--grid)}.section-head{grid-template-columns:1fr}.change{grid-template-columns:1fr}.impact-score{grid-column:1;text-align:left}.before-after{grid-template-columns:1fr}.arrow{transform:rotate(90deg)}.action-board{grid-template-columns:1fr}.filters{grid-template-columns:1fr}.evidence-row{grid-template-columns:1fr}.coverage-grid,.coverage-grid>.card{min-width:0}.coverage-table{width:100%;max-width:100%;overflow-x:auto}.coverage-row{min-width:620px}.span-3,.span-4,.span-6,.span-8{grid-column:span 12}}
    @media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.sweep{animation:none}}
    @media print{.side,.filters,.sweep{display:none}.shell{display:block}.hero{min-height:0}.card,.change{break-inside:avoid}body::before{display:none}}
  </style>
</head>
<body>
  <a class="skip" href="#main">Skip to competitor intelligence</a>
  <div class="shell">
    <aside class="side">
      <div class="brand"><div class="brand-mark">RAD</div><div><strong>Startup Competitor Radar</strong><span>Change map</span></div></div>
      <nav aria-label="Report sections">
        <a href="#pulse">Market pulse</a><a href="#coverage">Coverage</a><a href="#changes">Changes</a><a href="#themes">Themes</a><a href="#actions">Actions</a><a href="#profiles">Profiles</a><a href="#evidence">Evidence</a><a href="#method">Method</a>
      </nav>
      <div class="side-status"><span class="live-dot"></span>${esc(meta.mode)} scan<br>${esc(meta.generated_at)}<br>${esc(meta.shareability || "public-source")}</div>
    </aside>
    <main id="main">
      <header class="hero">
        <div class="ticker">Cross-source intelligence · websites · search · X · GitHub · communities · news · archives · ${esc(meta.window)}</div>
        <div class="hero-grid">
          <div><div class="eyebrow">${esc(meta.startup)} / ${esc(meta.mode)} mode</div><h1>The market<em>moved.</em></h1><p class="hero-copy">${esc(verdict.headline || "Track what competitors change, why it matters, and what to do next.")}</p><div class="hero-note">${pill(meta.previous_snapshot ? "Snapshot comparison" : "Baseline only")}${pill(`${competitors.length} competitors`)}${pill(`${changes.length} material changes`)}</div></div>
          <div class="radar-wrap"><div class="radar" aria-label="Competitor movement radar"><div class="sweep"></div><div class="radar-core"></div>${radarBlips(changes, competitorById)}</div><div class="radar-stamp">${esc(strongest?.impact || "baseline")} movement<br>${esc(strongest?.impact_score ?? 0)}/100 peak</div></div>
        </div>
      </header>
      <div class="metrics">${metric(changes.length,"Material changes")}${metric(changes.filter((x)=>x.evidence_class==="confirmed_change").length,"Confirmed")}${metric(changes.filter((x)=>x.response_lane==="act").length,"Act now")}${metric(coverage.filter((x)=>x.status==="blocked").length,"Coverage gaps")}</div>

      <section id="pulse">
        ${sectionHead("01","Executive market pulse")}
        <div class="verdict"><div class="card acid verdict-main"><div class="label" style="color:#35431d">Strongest confirmed move</div><h3>${esc(verdict.strongest_confirmed_move || "No confirmed movement yet")}</h3><p>${esc(verdict.summary || "")}</p><div class="label" style="color:#35431d;margin-top:22px">Next monitoring step</div><strong>${esc(verdict.next_monitoring_step || "Refresh the watchlist after the next material signal.")}</strong></div><div class="verdict-side"><div class="card signal-line weak"><div class="label">Important weak signal</div><h3>${esc(verdict.important_weak_signal || "None")}</h3></div><div class="card signal-line danger"><div class="label">Most dangerous uncertainty</div><h3>${esc(verdict.dangerous_uncertainty || "No uncertainty supplied")}</h3></div></div></div>
      </section>

      <section id="coverage">
        ${sectionHead("02","Coverage and source health")}
        <div class="coverage-grid"><div class="card"><div class="label">Source matrix</div>${coverageMatrix(coverage,competitors)}</div><div class="card"><div class="label">Coverage status</div><div class="coverage-summary">${coverageMetric(coverage,"available")}${coverageMetric(coverage,"partial")}${coverageMetric(coverage,"blocked")}${coverageMetric(coverage,"not_found")}</div><p style="margin-top:22px;color:var(--muted)">Blocked and missing sources remain visible. They reduce confidence and can prevent removal detection.</p></div></div>
      </section>

      <section id="changes">
        ${sectionHead("03","Material changes")}
        <div class="filters" aria-label="Change filters"><input id="changeSearch" type="search" placeholder="Search movements…" aria-label="Search changes">${select("competitorFilter","All competitors",competitors.map((x)=>({value:x.id,label:x.name})))}${select("categoryFilter","All categories",categories)}${select("impactFilter","All impacts",impacts)}<div class="count"><span id="changeCount">${changes.length} changes</span></div></div>
        <div class="change-list" id="changeList">${[...changes].sort((a,b)=>Number(b.impact_score||0)-Number(a.impact_score||0)).map((item)=>changeCard(item,competitorById)).join("")}</div>
      </section>

      <section id="themes">
        ${sectionHead("04","Cross-competitor movement")}
        <div class="theme-grid">${themes.map((item)=>themeCard(item,competitorById)).join("")||emptyCard("No cross-competitor theme is sufficiently supported.")}</div>
        <div class="card" style="margin-top:12px"><div class="label">Movement timeline</div><div class="timeline">${[...changes].sort((a,b)=>String(b.published_at||b.detected_at||"").localeCompare(String(a.published_at||a.detected_at||""))).map((item)=>timelineItem(item,competitorById)).join("")}</div></div>
      </section>

      <section id="actions">
        ${sectionHead("05","Response board")}
        <div class="action-board">${actionLane("act",actions.act)}${actionLane("investigate",actions.investigate)}${actionLane("watch",actions.watch)}${actionLane("ignore",actions.ignore)}</div>
      </section>

      <section id="profiles">
        ${sectionHead("06","Competitor profiles")}
        <div class="profiles">${competitors.map(profileCard).join("")}</div>
      </section>

      <section id="uncertainty">
        ${sectionHead("07","Uncertainty and counter-evidence")}
        <div class="uncertainty-grid">${uncertainties.map(uncertaintyCard).join("")||emptyCard("No explicit uncertainty was supplied. Add limitations before sharing the report.")}</div>
      </section>

      <section id="evidence">
        ${sectionHead("08","Evidence ledger")}
        <div class="filters evidence-filters" aria-label="Evidence filters"><input id="evidenceSearch" type="search" placeholder="Search evidence, URL, observation…" aria-label="Search evidence">${select("sourceFilter","All source types",sourceTypes)}${select("groupFilter","All source groups",sourceGroups)}<div class="count"><span id="evidenceCount">${evidence.length} items</span></div></div>
        <div class="ledger" id="evidenceList">${evidence.map((item)=>evidenceRow(item,competitorById)).join("")}</div>
      </section>

      <section id="method">
        ${sectionHead("09","Snapshot methodology")}
        <div class="method-grid">${methodCard("01","Discover",methodology.discovery || "Search broadly across public sources and open the original destination.")}${methodCard("02","Verify",methodology.verification || "Resolve identity, preserve evidence, compare stable signal keys, and record coverage gaps.")}${methodCard("03","Respond",methodology.response || "Separate facts from inference, score impact and confidence, then choose act, investigate, watch, or ignore.")}</div>
      </section>
      <footer>Generated by Startup Competitor Radar · Public evidence can inform strategy; it cannot prove private roadmap, adoption, causation, or business performance.</footer>
    </main>
  </div>
  <script>
    (() => {
      const changeRows=[...document.querySelectorAll('.change')], evidenceRows=[...document.querySelectorAll('.evidence-row')];
      const changeSearch=document.getElementById('changeSearch'), competitor=document.getElementById('competitorFilter'), category=document.getElementById('categoryFilter'), impact=document.getElementById('impactFilter'), changeCount=document.getElementById('changeCount');
      const evidenceSearch=document.getElementById('evidenceSearch'), source=document.getElementById('sourceFilter'), group=document.getElementById('groupFilter'), evidenceCount=document.getElementById('evidenceCount');
      function filterChanges(){const q=changeSearch.value.trim().toLowerCase();let visible=0;for(const row of changeRows){const show=(!q||row.dataset.search.includes(q))&&(!competitor.value||row.dataset.competitor===competitor.value)&&(!category.value||row.dataset.category===category.value)&&(!impact.value||row.dataset.impact===impact.value);row.classList.toggle('hidden',!show);if(show)visible++}changeCount.textContent=visible+(visible===1?' change':' changes')}
      function filterEvidence(){const q=evidenceSearch.value.trim().toLowerCase();let visible=0;for(const row of evidenceRows){const show=(!q||row.dataset.search.includes(q))&&(!source.value||row.dataset.source===source.value)&&(!group.value||row.dataset.group===group.value);row.classList.toggle('hidden',!show);if(show)visible++}evidenceCount.textContent=visible+(visible===1?' item':' items')}
      [changeSearch,competitor,category,impact].forEach((control)=>control.addEventListener(control===changeSearch?'input':'change',filterChanges));
      [evidenceSearch,source,group].forEach((control)=>control.addEventListener(control===evidenceSearch?'input':'change',filterEvidence));
      document.querySelectorAll('a[href^="#evidence-"]').forEach((link)=>link.addEventListener('click',()=>{evidenceSearch.value='';source.value='';group.value='';filterEvidence()}));
    })();
  </script>
</body>
</html>`;
}

function metric(value,label){return `<div class="metric"><strong>${esc(value)}</strong><span>${esc(label)}</span></div>`}
function sectionHead(index,title){return `<div class="section-head"><div class="index">${index} / 09</div><h2>${esc(title)}</h2></div>`}
function pill(value,extra=""){return `<span class="pill ${safeClass(extra)}">${esc(value)}</span>`}
function radarBlips(changes,competitorById){return changes.slice(0,7).map((item,index)=>{const angle=(index*137.5+25)*Math.PI/180;const radius=18+(Number(item.impact_score||50)%30);const x=50+Math.cos(angle)*radius;const y=50+Math.sin(angle)*radius;return `<span class="blip ${Number(item.impact_score)>=80?'hot':''} ${x>72?'edge':''}" style="left:${x}%;top:${y}%" data-label="${esc(competitorById.get(item.competitor_id)?.name||item.competitor_id)}"></span>`}).join("")}
function coverageMetric(coverage,status){const count=coverage.filter((item)=>item.status===status).length;return `<div class="card"><strong>${count}</strong><span class="label">${esc(status.replaceAll('_',' '))}</span></div>`}
function coverageMatrix(coverage,competitors){const groups=["official_web","code_releases","search_news","public_social","community_reviews"];const header=`<div class="coverage-row header"><span>Competitor</span>${groups.map((x)=>`<span>${esc(shortGroup(x))}</span>`).join("")}</div>`;const rows=competitors.map((competitor)=>`<div class="coverage-row"><strong>${esc(competitor.name)}</strong>${groups.map((group)=>{const record=coverage.find((x)=>x.competitor_id===competitor.id&&x.source_group===group);const status=record?.status||"not_found";return `<span class="status ${safeClass(status)}" title="${esc(record?.notes||'')}">${esc(status.replaceAll('_',' '))}</span>`}).join("")}</div>`).join("");return `<div class="coverage-table">${header}${rows}</div>`}
function shortGroup(value){return ({official_web:"Official",code_releases:"Code",search_news:"Search",public_social:"Social",community_reviews:"Community"})[value]||value}
function changeCard(item,competitorById){const competitor=competitorById.get(item.competitor_id);const search=[item.id,competitor?.name,item.headline,item.category,item.why_it_matters,item.recommended_response,item.before,item.after].filter(Boolean).join(' ').toLowerCase();return `<article class="card change" data-search="${esc(search)}" data-competitor="${esc(item.competitor_id)}" data-category="${esc(item.category)}" data-impact="${esc(item.impact)}"><div class="change-meta"><strong>${esc(competitor?.name||item.competitor_id)}</strong>${esc(item.category)}<br>${esc(item.change_type)}<br>${esc(item.published_at||item.detected_at||'date unknown')}<div class="chips" style="margin-top:12px">${pill(item.evidence_class,item.evidence_class)}${pill(item.confidence,item.confidence)}</div></div><div><h3>${esc(item.headline)}</h3><div class="before-after"><div class="state"><span>Before</span>${esc(valueText(item.before))}</div><div class="arrow">→</div><div class="state"><span>After</span>${esc(valueText(item.after))}</div></div><p>${esc(item.why_it_matters)}</p><div class="change-response"><div class="label">Recommended response · ${esc(item.response_lane)}</div><p><strong>${esc(item.recommended_response)}</strong></p><p class="do-not">Do not: ${esc(item.do_not)}</p><div class="chips">${refs(item.evidence_ids)}</div></div></div><div class="impact-score"><strong>${esc(item.impact_score)}</strong><span>Impact / 100</span><span>${esc(item.score_completeness)} complete</span></div></article>`}
function themeCard(item,competitorById){return `<article class="card theme"><div class="label">${esc(item.confidence)} confidence · ${asArray(item.change_ids).length} changes</div><h3>${esc(item.name)}</h3><p>${esc(item.statement)}</p><p><strong>Inference:</strong> ${esc(item.interpretation)}</p>${item.counter_evidence?`<p class="do-not"><strong>Counter-evidence:</strong> ${esc(item.counter_evidence)}</p>`:""}<div class="competitors">${asArray(item.competitor_ids).map((id)=>competitorById.get(id)?.name||id).join(" · ")}</div><div class="chips" style="margin-top:12px">${refs(item.evidence_ids)}</div></article>`}
function timelineItem(item,competitorById){return `<div class="timeline-item"><div class="timeline-date">${esc(item.published_at||item.detected_at||"unknown")}</div><div class="timeline-rail"><i></i></div><div class="timeline-copy"><strong>${esc(competitorById.get(item.competitor_id)?.name||item.competitor_id)} — ${esc(item.headline)}</strong><span class="label">${esc(item.category)} · ${esc(item.evidence_class)}</span></div></div>`}
function actionLane(name,items){return `<div class="lane ${safeClass(name)}"><div class="label">Response lane</div><h3>${esc(name)}</h3>${asArray(items).map((item)=>`<div class="action-item"><strong>${esc(item.title)}</strong><p>${esc(item.action)}</p>${item.do_not?`<p class="do-not">Do not: ${esc(item.do_not)}</p>`:""}<div class="chips">${asArray(item.change_ids).map((id)=>pill(id)).join("")}</div></div>`).join("")||`<div class="action-item">No supported action.</div>`}</div>`}
function profileCard(item){return `<article class="card profile"><div class="label">${esc(item.category)} competitor</div><h3 class="profile-name">${esc(item.name)}</h3><div class="movement">${esc(item.movement_score??0)}</div><div class="label">Movement score</div><dl><dt>Positioning</dt><dd>${esc(item.positioning)}</dd><dt>Audience</dt><dd>${esc(item.primary_audience)}</dd><dt>Pricing</dt><dd>${esc(item.pricing_summary)}</dd><dt>Changes</dt><dd>${esc(item.material_change_count)}</dd><dt>Checked</dt><dd>${esc(item.last_checked)}</dd></dl>${safeUrl(item.domain)?`<a class="source-link" href="${esc(item.domain)}">${esc(item.domain)}</a>`:""}</article>`}
function uncertaintyCard(item){return `<article class="card uncertainty"><div class="label">${esc(item.severity||"uncertainty")}</div><h3>${esc(item.title)}</h3><p>${esc(item.explanation)}</p><p><strong>Needed:</strong> ${esc(item.evidence_needed||"Additional comparable evidence")}</p><div class="chips">${refs(item.evidence_ids)}</div></article>`}
function evidenceRow(item,competitorById){const search=[item.id,item.title,item.observation,item.excerpt,item.url,item.source_type,item.source_group,competitorById.get(item.competitor_id)?.name].filter(Boolean).join(' ').toLowerCase();return `<article class="evidence-row" id="evidence-${esc(item.id)}" data-search="${esc(search)}" data-source="${esc(item.source_type)}" data-group="${esc(item.source_group)}"><div class="evidence-id">${esc(item.id)}</div><div><strong>${esc(item.title)}</strong><div class="observation">${esc(item.observation)}</div>${item.excerpt?`<div class="excerpt">“${esc(item.excerpt)}”</div>`:""}<div class="chips" style="margin-top:9px">${pill(item.authority)}${pill(item.confidence||"unknown")}</div></div><div class="evidence-meta"><strong>${esc(competitorById.get(item.competitor_id)?.name||item.competitor_id)}</strong><br>${esc(item.source_type)}<br>${esc(item.source_group)}</div><div class="evidence-meta">Published<br>${esc(item.published_at||"unknown")}<br>Captured<br>${esc(item.captured_at)}</div><div class="evidence-meta"><a class="source-link" href="${esc(safeUrl(item.url))}">Open source ↗</a><br>${esc(item.access_status||"available")}</div></article>`}
function methodCard(index,title,text){return `<article class="card method-step"><strong>${index}</strong><h3>${esc(title)}</h3><p>${esc(text)}</p></article>`}
function emptyCard(text){return `<div class="card"><p>${esc(text)}</p></div>`}
function refs(ids){return asArray(ids).map((id)=>`<a class="evidence-link" href="#evidence-${esc(id)}">${esc(id)}</a>`).join("")}
function select(id,label,options){const normalized=options.map((item)=>typeof item==="string"?{value:item,label:item}:item);return `<select id="${id}" aria-label="${esc(label)}"><option value="">${esc(label)}</option>${normalized.map((item)=>`<option value="${esc(item.value)}">${esc(item.label)}</option>`).join("")}</select>`}
function valueText(value){if(value===null||value===undefined)return "Not observed";if(typeof value==="object")return value.display_value??JSON.stringify(value);return String(value)}
function asArray(value){return Array.isArray(value)?value:[]}
function unique(values){return [...new Set(values)]}
function safeClass(value){return String(value||"unknown").toLowerCase().replace(/[^a-z0-9-]/g,"-")}
function safeUrl(value){if(!value)return "";try{const url=new URL(value);return ["http:","https:"].includes(url.protocol)?url.toString():""}catch{return ""}}
function esc(value){return String(value??"").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#039;")}
