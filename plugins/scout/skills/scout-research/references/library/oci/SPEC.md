# Open Competitive Intelligence Specification (OCI)

**Version:** 0.1 (draft for public comment)
**Status:** Open draft — breaking changes expected before 1.0
**License:** MIT (see `LICENSE`). Fork it, vendor it, implement it, argue with it.
**Scope:** A portable specification for a **competitive intelligence skill suite** — seven agent skills, the data contracts between them, the evidence discipline they must honour, and the conformance levels an implementation can claim.

> **Independence notice.** This specification describes a *workflow category* — competitive enablement — served today by commercial platforms including Klue, Crayon, and Kompyte. It is not affiliated with, endorsed by, or derived from any vendor's product, source code, or documentation. It makes no claims about how any vendor implements anything. Product names are used only to identify the category a reader already knows.

---

## 0. The one-paragraph version

Competitive intelligence is four questions asked over and over: *What are competitors doing? How do we compare? What should sellers say or do? What are we learning from real deals?* The industry answers them by selling a database with a workflow wrapped around it. This spec answers them with **small composable skills over a plain-file evidence base**, and argues that the parts a platform used to be required for — research labour, synthesis, format transformation, per-deal tailoring — are now the cheapest parts, while the parts that actually decide whether the output is trustworthy — evidence discipline, freshness accounting, human gating, evaluation — are exactly what nobody standardizes. This spec standardizes those.

---

## 1. Why this spec exists

Three things changed at once:

1. **Research labour collapsed in price.** The expensive core of a CI function used to be a person reading competitor sites, filings, review platforms, and press, then writing it up. A capable model with web access does the first 80% of that pass in minutes.
2. **Synthesis and reformatting became free.** Turning a profile into a battlecard, a battlecard into a talk track, a quarter of signals into an exec brief — this is format transformation, and format transformation no longer needs a product feature.
3. **Context became available to the agent.** This is the real inversion. A CI platform knows the *competitor*. An agent sitting in the user's working environment can know the competitor **and** the customer, the deal, the stakeholder, last week's call, and the internal doc that contradicts the public claim — and reason across all of them in one pass.

That third point moves competitive intelligence from a **content-retrieval problem** to a **decision-support problem**. Static content cannot follow you into a specific opportunity. A skill can.

What did *not* get easier: not making things up. An agent that confidently invents a competitor's pricing tier, integration, or customer logo is worse than no CI function at all, because a seller will repeat it to a buyer who knows better. The majority of this document is therefore about evidence, not about prose generation.

### 1.1 Design stance

- **Small skills, shared contracts.** Seven skills, each owning one job, sharing one evidence model. Not one monolithic "CI agent".
- **The claim is the atom.** Profiles, battlecards, briefs, and coaching are all *projections* over a claim set. They are regenerated, never hand-maintained as the record.
- **The store is boring on purpose.** Plain files. Any implementation that satisfies §9's six operations conforms.
- **Read-heavy by default.** The suite researches, synthesizes, and recommends. Anything that leaves the building is drafted for a human, not sent.

---

## 2. Scope and non-goals

**In scope:** the skill contracts, the data contracts between them, evidence and freshness rules, composition, conformance levels, and an evaluation harness.

**Explicitly out of scope (v0.1):**

| Not specified | Why |
|---|---|
| Storage engine, file layout, database | §9 defines an interface; implementations choose |
| UI, dashboards, apps | Projections are data; rendering is the host's problem |
| Vendor-specific connectors | §10 specifies *capabilities*, not APIs |
| CRM writeback, autonomous outreach | Excluded by §11's human-gate rule in v0.1 |
| Crawling infrastructure, scrapers | See §3.6 — collection ethics constrain this deliberately |
| Attribution of revenue to CI | Measurable later; unmeasurable early; see §13.4 |

**This spec is not a scraper spec.** Nothing here licenses mass crawling, gated-content extraction, or ToS circumvention. See §3.6.

---

## 3. Normative principles

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are used as in RFC 2119.

### 3.1 Evidence before opinion

Every implementation MUST distinguish five epistemic states and MUST label which one any material assertion occupies:

| `epistemic_status` | Meaning | Example |
|---|---|---|
| `verified` | Directly attested by a source of record | A price published on the competitor's own pricing page |
| `reported` | Asserted by a named party, not independently confirmed | A seller's note that a buyer said X; a press claim |
| `inferred` | Reasoned from evidence, not stated by any source | "Their enterprise motion implies a security review step" |
| `hypothesis` | Plausible, untested, offered as a question | "They may be repositioning toward mid-market" |
| `unknown` | Explicitly not known | "Enterprise pricing is not public" |

An implementation MUST NOT present `inferred` or `hypothesis` content in the register of fact. The word "likely", "appears", or an explicit label is required in rendered output.

**A material claim is one a seller could repeat to a buyer, or a leader could act on.** Materiality is what triggers the strict rules; internal colour commentary does not need a citation.

### 3.2 Never invent

Implementations MUST NOT generate, without a cited source, any of:

- product capabilities or their absence
- prices, discounts, packaging, or contract terms
- named customers, logos, or case studies
- partnerships, integrations, or certifications
- win rates, market share, revenue, headcount, or funding
- buyer motivations attributed to a specific named account

For these categories, "no evidence found" is a required and acceptable output. `unknown` is a first-class answer and MUST be surfaced rather than smoothed over.

### 3.3 Freshness is part of truth

Competitive facts decay. Every claim MUST carry `source_date` and `retrieved_at`, and every projection MUST compute freshness rather than storing it as an author's opinion.

Freshness is derived from claim age against a per-category **half-life**:

| Category | Default half-life | Rationale |
|---|---|---|
| `pricing`, `packaging` | 90 days | Changes quietly and often |
| `product`, `feature`, `integration` | 180 days | Release cadence |
| `positioning`, `messaging` | 180 days | Site rewrites are episodic |
| `customer`, `partnership` | 270 days | Additive; rarely retracted |
| `leadership`, `funding`, `market` | 365 days | Slow-moving, well-reported |
| `objection`, `win-loss`, `sales-tactic` | 120 days | Tracks the competitor's current play |

Derived states: `fresh` (age < half-life), `aging` (1–2×), `stale` (> 2×). Implementations MAY tune half-lives per deployment but MUST document the table they use.

Stale claims are **not deleted**. They are marked, and MUST be visibly marked wherever they are rendered. A stale claim that a human re-confirms becomes a new claim citing the old one, not an edit of it.

### 3.4 Provenance survives every transformation

A claim's identity MUST survive into every projection that uses it. A battlecard line derived from three claims carries those three claim ids. This is what makes the difference between "the agent said it" and "here is why".

Corollary: **projections are regenerable, not editable**. If a human disagrees with a battlecard line, the correction belongs in the claim set (a new claim, a supersession, a confidence downgrade), after which the battlecard is regenerated. Implementations SHOULD make hand-editing a projection either impossible or visibly marked as a fork.

### 3.5 Context beats content

Where deal context is available, skills MUST prefer it over generic guidance, and MUST state what context they lacked. A recommendation made without knowing the stage, the persona, or the stated criteria is worth less than one that says so.

Implementations MUST degrade gracefully: **every input except the subject is optional**. A skill MUST NOT fail because one source is absent; it produces a thinner answer and names the gap.

### 3.6 Lawful and ethical collection

Implementations MUST restrict collection to sources they are entitled to read: public web pages consistent with the publisher's terms and `robots.txt`, materials the operating organization already lawfully holds, and information volunteered by buyers who know who is asking.

Implementations MUST NOT:

- misrepresent identity or purpose to obtain competitor information (pretexting), including posing as a prospect, candidate, customer, or journalist;
- ingest material obtained in breach of a confidentiality obligation, including a competitor's documents received under NDA by any employee;
- extract content from behind an authentication or paywall the operator is not licensed to use that way;
- record or transcribe calls where the applicable jurisdiction requires consent that was not obtained.

Where a jurisdiction or an industry code (e.g. SCIP's ethics code) is stricter, the stricter rule governs. An implementation SHOULD record the collection method on each claim's source so an auditor can check this after the fact.

---

## 4. The loop

```
Observe → Research → Synthesize → Position → Coach → Learn → (Observe)
```

| Stage | Skill | Produces |
|---|---|---|
| Observe | `competitive-change-monitor` | change events |
| Research | `competitor-research` | claims → competitor profile |
| Synthesize | `competitive-brief` | periodic digest |
| Position | `battlecard-builder` | battlecard |
| Coach | `deal-compete-coach` | deal brief |
| Learn | `win-loss-analyzer` | win-loss records → claims |
| Ask (any point) | `ask-competitive-intel` | grounded answer |

V1 is the three skills that form the minimum useful cycle — **Research → Position → Act in deal** (`competitor-research`, `battlecard-builder`, `deal-compete-coach`). The other four make the loop continuous and are worth nothing without a populated claim set.

---

## 5. Data contracts

These contracts are the actual interoperability surface. Two implementations that agree on §5 can exchange evidence bases, share golden sets, and swap skills. YAML is shown for readability; JSON is equally conformant.

### 5.1 Claim — the atom

```yaml
id: clm-2026-04-17-acme-pricing-tiers-01   # stable, never reused
subject:
  entity: acme                              # required; slug from the entity registry
  product: acme-platform                    # optional
category: pricing                            # §5.6 taxonomy
statement: >
  Acme publishes three tiers (Starter, Growth, Enterprise); Enterprise
  pricing is not published and is described as "contact sales".
epistemic_status: verified                   # §3.1
source:
  class: vendor-primary                      # §6.1
  ref: "https://acme.example/pricing"        # URL, doc id, message permalink, interview id
  excerpt: "Enterprise — contact sales"      # short verbatim anchor; SHOULD be present
  method: web-read                           # how it was obtained (§3.6 auditability)
source_date: 2026-04-10                      # when the source was published/last updated
retrieved_at: 2026-04-17                     # when we read it
confidence: high                             # §6.2
corroborated_by: [clm-2026-03-02-acme-pricing-tiers-02]
conflicts_with: []
supersedes: null                             # claim id this replaces
scope:                                        # optional qualifiers; absent = general
  segment: enterprise
  geography: NA
  persona: null
tags: []
```

**Required:** `id`, `subject.entity`, `category`, `statement`, `epistemic_status`, `source.class`, `source.ref`, `retrieved_at`, `confidence`.
**Derived, never authored:** freshness (§3.3).
**Immutable:** claims are append-only. Corrections are new claims with `supersedes`. Nothing is edited in place; nothing is deleted.

> **Note on the source spec this replaces.** An earlier draft carried `confidence`, `evidence_strength`, and `freshness` as three authored scalars. They overlap and drift apart in practice. This spec keeps **one authored scalar** (`confidence`, computed by rubric from source class and corroboration) and makes freshness **derived**. Source class carries what `evidence_strength` was reaching for.

### 5.2 Entity — the subject registry

```yaml
id: acme
name: "Acme Corp"
kind: competitor            # competitor | partner | adjacent | self
aliases: ["Acme Software", "AcmeCo"]
domains: ["acme.example"]
watch: true                 # in scope for change monitoring
segments: ["enterprise", "mid-market"]
first_tracked: 2025-11-02
notes: null
```

`self` is a first-class entity kind: a suite that has no claims about *your own* product cannot evaluate defensibility (§7.2) and will produce differentiation a seller cannot prove.

### 5.3 Profile — a projection

```yaml
kind: profile
subject: acme
generated_at: 2026-04-17
claim_window: { from: 2025-06-01, to: 2026-04-17 }
sections:
  executive_summary: [...]     # each item: { text, claims: [ids] }
  snapshot: {...}
  positioning: {...}
  product: {...}
  buyer_icp: {...}
  strengths: [...]
  vulnerabilities: [...]       # each labelled with epistemic_status
  recent_changes: [...]
  implications: { product: [...], marketing: [...], sales: [...] }
  open_questions: [...]        # the unknowns, stated as questions
coverage:
  claims_total: 84
  fresh: 61
  aging: 17
  stale: 6
  categories_uncovered: ["security", "partnership"]
```

`coverage` is mandatory and is the profile's honesty budget: a reader MUST be able to see how much of the picture is actually evidenced.

### 5.4 Battlecard — a projection for sellers

```yaml
kind: battlecard
subject: acme
audience: { persona: cio, segment: enterprise, geography: NA }   # optional filters
generated_at: 2026-04-17
sections:
  one_line_positioning: { text: "...", claims: [...] }
  when_they_win: [ { text, claims } ]
  when_we_win:   [ { text, claims } ]
  differentiators:                       # each MUST pass the §7.2 three-part test
    - { text, claims, provable_by: "doc/demo/customer-ref" }
  discovery_questions: [ { text, reveals } ]
  competitive_traps:  [ { text, tradeoff_exposed } ]
  likely_competitor_claims: [ { text, claims, our_response } ]
  objection_handling:
    - buyer_says: "..."
      usually_means: "..."
      response: "..."
      proof: { text, claims }
  proof_points: [ { text, claims } ]
  avoid_saying: [ { text, reason: "unsupported|outdated|misleading|needlessly-negative" } ]
  talk_track: "..."                       # short, seller-ready
health:
  stale_claims_used: 2
  unsourced_lines: 0                      # MUST be 0 for material lines
```

`avoid_saying` is a required section, not a nicety. It is the only place in the suite where the system actively removes ammunition, and it is the section that keeps a battlecard from becoming a liability in a buyer's inbox.

### 5.5 Deal brief, change event, win-loss record

```yaml
kind: deal-brief
deal_ref: "globex-platform-2026Q2"      # opaque; the CRM's id if one exists
competitor: acme
generated_at: 2026-04-17
deal_read: "..."                         # where this stands, honestly
what_matters_most: [ { priority, evidence_ref } ]
competitive_dynamic: "..."               # why the competitor is credible here
our_best_angle: { text, claims }
risks: [ { risk, severity, basis } ]     # ranked
moves:                                   # ranked; every move has all three fields
  - action: "..."
    rationale: "..."
    intended_outcome: "..."
questions_for_next_call: [...]
talk_track: "..."
proof_to_bring: [ { text, claims } ]
do_not: [ { text, reason } ]
missing_context: [...]                   # what the agent still does not know
confidence: medium
```

```yaml
kind: change-event
subject: acme
detected_at: 2026-04-17
change_type: pricing                     # §5.6 taxonomy
before: [clm-...]                        # claim ids superseded
after:  [clm-...]                        # new claims
significance: material                   # material | notable | noise
affected: [sales, product-marketing]
recommended_action: "..."
```

```yaml
kind: win-loss
deal_ref: "globex-platform-2026Q2"
outcome: loss                            # win | loss | no-decision
competitor: acme
seller_reported_reason: "lost on price"          # what the rep recorded
buyer_evidenced_reason:                          # what the buyer actually said
  statement: "..."
  source: { class: buyer-direct, ref: "interview-2026-05-02" }
  epistemic_status: reported
decision_criteria: [...]
objections_encountered: [...]
product_gaps: [...]
claims_generated: [clm-...]
```

The `seller_reported_reason` / `buyer_evidenced_reason` split is the single most valuable field pair in the suite. Seller-reported loss reasons are systematically biased toward price and away from execution; a system that conflates the two will teach the organization the wrong lesson at scale.

### 5.6 Taxonomies

**Claim categories:** `positioning`, `product`, `feature`, `pricing`, `packaging`, `integration`, `security`, `compliance`, `market`, `customer`, `partnership`, `messaging`, `go-to-market`, `objection`, `win-loss`, `sales-tactic`, `product-gap`, `leadership`, `funding`.

**Change types:** `launch`, `pricing`, `packaging`, `positioning`, `integration`, `customer`, `partnership`, `leadership`, `acquisition`, `funding`, `hiring-pattern`, `sentiment-shift`.

Implementations MAY extend both lists and MUST document extensions. Consumers MUST tolerate unknown values rather than dropping the record.

---

## 6. Evidence standards

### 6.1 Source classes

Ordered by *default* weight, not absolute authority:

| Class | Examples |
|---|---|
| `vendor-primary` | The competitor's own site, docs, pricing page, changelog, status page |
| `regulatory` | Filings, registrations, certifications, patents, tender awards |
| `buyer-direct` | Win-loss interviews, buyer statements in your own calls, RFP responses |
| `third-party-research` | Analyst reports, benchmark studies with disclosed method |
| `press` | Reputable trade and business press |
| `review-platform` | Public software review sites, app stores, community forums |
| `internal-observation` | Seller notes, Slack field intel, SE observations |
| `social` | Posts, threads, job listings, conference talks |
| `inference` | No source; reasoning only — MUST be labelled per §3.1 |

**Precedence is contextual, not absolute.** Buyer feedback outranks vendor documentation on *perceived* usability, onboarding pain, or support quality. Vendor documentation outranks a buyer's recollection on *what the product does*. Implementations MUST apply the hierarchy per category rather than globally, and SHOULD document their per-category ordering.

### 6.2 Confidence rubric

`confidence` is computed, not vibed:

| Level | Condition |
|---|---|
| `high` | Authoritative first-party evidence for its category, **or** ≥2 independent sources agreeing, and `fresh` |
| `medium` | One reliable source, **or** multiple weak sources agreeing, **or** high-quality evidence now `aging` |
| `low` | Anecdotal, single weak source, `stale`, ambiguous, or inferred |

"Independent" means different origin, not different URL. Three articles rewriting one press release are **one** source.

### 6.3 Conflict handling

When claims conflict, an implementation MUST surface the conflict rather than silently choosing. The rendered form is:

> Pricing: *contested.* Vendor site lists three tiers (verified, 2026-04-10). Two buyers reported a fourth "Platform" tier in negotiation (reported, 2026-02, 2026-03).

Silent resolution is the failure mode that destroys trust fastest, because the losing claim is usually the one the buyer is holding.

---

## 7. The skills

Each skill is specified as a contract. An implementation conforms if it satisfies **Job**, **Produces**, **MUST**, and **Done when** — regardless of how the skill is authored, prompted, or hosted.

### 7.0 Common contract (applies to all seven)

- **MUST** accept a subject with *no* other input and still produce useful output.
- **MUST** label epistemic status on material assertions (§3.1) and cite claim ids in projections (§3.4).
- **MUST** state what it did not know, in a named section.
- **MUST NOT** perform an external side effect (post, send, write to a system of record) without explicit user intent for that action (§11).
- **SHOULD** report its evidence window and stale-claim count.

---

### 7.1 `competitor-research`

**Job.** Build or refresh an evidence-backed understanding of one entity.

**Triggers.** "Research Acme." · "What do we know about X?" · "Competitor profile for X." · "How does X position itself?" · "What changed with X?" · "Compare what X says publicly against what our team has seen."

**Inputs.** Required: entity name. Optional: URL, market, persona, products, comparison entity, deal context, internal docs, seller notes, depth.

**Reads.** Web; internal document sources; prior claims for this entity.

**Produces.** New/updated **claims** (§5.1) and a **profile** projection (§5.3).

**Research dimensions.** Company · positioning · product & capabilities · pricing & packaging · customers · go-to-market · strengths · vulnerabilities · recent changes.

**MUST.**
- Emit claims *before* prose. The profile is generated from claims; a profile with assertions that trace to no claim is non-conformant.
- Distinguish verified limitation / buyer complaint / internal observation / inferred vulnerability in the vulnerabilities section.
- Return `unknown` for unpublished pricing rather than estimating from weak signal.
- Reconcile against existing claims: new evidence that contradicts a stored claim MUST create a `supersedes` chain or a recorded conflict, never a silent overwrite.

**Done when.** A reader can see the claim behind every material line, and the `coverage` block shows what is thin.

---

### 7.2 `battlecard-builder`

**Job.** Turn evidence into compact seller guidance optimized for decisions, not completeness.

**Triggers.** "Build a battlecard for X." · "How do we position against X?" · "What should reps say when X comes up?" · "Turn this profile into a battlecard."

**Inputs.** Required: entity. Strongly preferred: a current profile, first-party positioning (`self` entity claims), known differentiation. Optional: persona, segment, geography, use case, stage, existing battlecard, recent win-loss findings.

**Produces.** A **battlecard** projection (§5.4).

**The three-part test.** Every differentiator MUST pass, or be cut or qualified:

1. **Is it true?** — traces to a claim of `medium` confidence or better.
2. **Is it relevant?** — connects to a decision criterion a buyer in this audience actually uses.
3. **Can a seller prove it?** — `provable_by` names a document, a demo step, or a customer reference.

**MUST.**
- Frame comparatively, not pejoratively. The conformant register is *"X is strong when the buyer prioritizes A; we are stronger when B and C matter; here is how to find out which applies"* — not *"X is bad."*
- Populate `avoid_saying` with any claim that is unsupported, stale, misleading, or gratuitously negative — including ones the operator's own team repeats.
- Emit zero unsourced material lines (`health.unsourced_lines == 0`).

**Done when.** A rep reading it for ninety seconds before a call knows what to ask, what to expect, and what not to say.

---

### 7.3 `deal-compete-coach`

**Job.** Convert competitive evidence plus live deal context into what to do next in one specific opportunity. **This is the highest-value skill in the suite** and the one a static content library structurally cannot provide.

**Triggers.** "Help me win this deal against X." · "How do I handle X at Globex?" · "Prep me for tomorrow's competitive call." · "Review this deal and tell me how to position."

**Inputs.** Required: a deal description *or* an opportunity reference. Preferred: competitor, stage, personas, requirements, emails, notes, transcripts, prior objections, stated criteria, timeline, buyer sentiment.

**Reads.** Deal context from whatever connectors exist (§10); the claim set for the competitor and for `self`.

**Produces.** A **deal brief** (§5.5). SHOULD emit new claims for anything learned about the competitor (an objection heard, a tactic observed) — this is how the loop closes.

**Analysis frame.** Deal state · buyer priorities · competitive position (ours / theirs / unclear) · decision criteria (**explicit and inferred kept separate**) · risks · opportunities.

**MUST.**
- Rank moves, and give each one `action`, `rationale`, and `intended_outcome`. An unranked list of ten ideas is a non-answer.
- Keep `missing_context` honest and specific — "no stated evaluation criteria" beats "limited information".
- Populate `do_not` — the tactics likely to *hurt* this deal.
- Not fabricate deal facts to fill the template. Absent context is named, never invented.

**SHOULD NOT** produce a full battlecard unless the user asks; the coach's output is deal-shaped, not library-shaped.

**Done when.** It materially changes what the rep does next. If the brief would be identical for any deal against this competitor, it has failed regardless of accuracy.

---

### 7.4 `competitive-change-monitor`

**Job.** Detect material change without generating noise.

**Detects.** Pricing · launches · positioning · integrations · customers · partnerships · leadership · acquisitions · funding · hiring patterns · review-sentiment shifts.

**Produces.** **Change events** (§5.5) and the claims behind them.

**MUST.**
- Classify every event `material` / `notable` / `noise` and suppress `noise` from digests by default.
- Express change as a claim delta (`before` → `after` ids), not as prose about a page having changed.
- Name affected teams and a recommended action; an event nobody owns is noise by definition.
- Respect §3.6 — monitoring is periodic reading of sources the operator may read, not crawling infrastructure.

**Note.** Where the claim store is version-controlled, change detection is substantially *diffing the claim set over time* rather than a separate pipeline. That is a deliberate consequence of §5.1's append-only rule.

---

### 7.5 `win-loss-analyzer`

**Job.** Turn actual outcomes into reusable competitive learning.

**Inputs.** Buyer interviews, call transcripts, seller notes, CRM fields, closed-opportunity data, emails.

**Produces.** **Win-loss records** (§5.5) and claims in the `win-loss`, `objection`, `product-gap`, and `sales-tactic` categories.

**MUST.**
- Keep `seller_reported_reason` and `buyer_evidenced_reason` separate in every record, and report the divergence rate in aggregate analyses. This divergence is itself a finding about the sales organization.
- Attribute patterns to a sample size. "Lost on price in 3 of 4 enterprise deals where X was present" is a finding; "we lose on price" is folklore.
- Segment before generalizing — a pattern that holds in mid-market and reverses in enterprise MUST NOT be reported as a single pattern.

---

### 7.6 `competitive-brief`

**Job.** A recurring digest for a named audience — executives, product marketing, sales leadership, sellers, or product.

**Produces.** A brief: *what changed · why it matters · deals affected · recommended actions · what we're watching next.*

**MUST.** Prioritize significance over volume; state the period covered; carry provenance; and be capable of returning "nothing material changed this period" — a brief that always finds five things is a brief nobody reads by month three.

---

### 7.7 `ask-competitive-intel`

**Job.** Conversational access to the evidence base.

**Triggers.** "How does X price enterprise?" · "Who's strongest in healthcare?" · "Which competitor shows up most in our losses?" · "What changed with X this quarter?" · "How do I position against X to a CIO?"

**MUST.**
- Answer from **retrieved claims**, not model memory. An answer with no retrieval is non-conformant even when correct.
- Surface staleness inline ("as of 2026-01, now `stale`") and say "we have no evidence on that" when the store is silent.
- Offer the gap as an action: an unanswerable question SHOULD propose a `competitor-research` run scoped to it.

---

## 8. Composition

Skills compose through the claim store, not through each other's prose.

```
"Research Acme"                    → competitor-research
"Battlecard for Acme"              → [research if evidence thin or stale] → battlecard-builder
"Help me beat Acme at Globex"      → deal context + existing claims
                                     → [refresh only material, stale claims]
                                     → deal-compete-coach
"What changed this month?"         → change-monitor output → competitive-brief
"Why did we lose Globex?"          → win-loss-analyzer → claims → (feeds all of the above)
```

Rules:

1. **Never re-research what is fresh.** A skill downstream of `competitor-research` MUST check the store before triggering a research pass, and SHOULD refresh only the specific stale claims it needs.
2. **Projections never read other projections.** A battlecard reads *claims*, not a profile's prose. Otherwise errors compound silently through the chain.
3. **Each skill writes claims for what it learns.** The coach and the win-loss analyzer are producers, not only consumers. This is what makes the system compound instead of decay.

---

## 9. The store interface

Any storage that supports these six operations conforms. Plain files in a git repository are the reference profile; a database, an object store, or a wiki with structured pages are equally conformant.

| Operation | Contract |
|---|---|
| `put_claim(claim)` | Append-only. Rejects reuse of an existing `id`. |
| `get_claims(filter)` | By entity, category, scope, date range, confidence, freshness. |
| `supersede(old_id, new_claim)` | Writes the new claim and the link. Never mutates or deletes the old. |
| `list_entities()` | The registry (§5.2), including `self`. |
| `append_event(event)` | Append-only activity/audit log: what ran, what it wrote, who approved. |
| `put_projection(kind, subject, body)` | Stores a regenerable artifact with its `generated_at` and claim references. |

Requirements: ids stable and never reused; **nothing destructive** (correction is addition); every write attributable to a skill run and, where a human gate applied, to the approver.

Why files and version control are the reference profile: they give diffing, history, review, branching, access control, and offline use without a service, and they make the audit trail the *same object* as the data.

---

## 10. Connectors — capabilities, not vendors

Skills MUST be written against capability verbs, never product names:

| Capability | Satisfied by (examples) |
|---|---|
| `web.read` | Any browsing/fetch tool, within §3.6 |
| `documents.search` | Drive, SharePoint, Notion, a local folder, a wiki |
| `messages.search` | Slack, Teams, an export |
| `mail.search` | Gmail, Outlook, an mbox |
| `deals.read` | Any CRM, a spreadsheet, a pasted summary |
| `calls.read` | Any conversation-intelligence tool, a transcript file |
| `publish.draft` | Doc creation, message draft, mail draft — **draft only** |

A skill says *"retrieve recent deal context from available systems"*, never *"query object X in system Y"*. This is what lets one skill definition run in a Fortune-500 stack and in a two-person company with a folder of notes.

**Evidence precedence by connector:** anything from `messages.*` defaults to `internal-observation` and `epistemic_status: reported` unless corroborated. Field intel is valuable and is not fact.

---

## 11. Human control

V1 is read-heavy by design. Skills MAY search, synthesize, analyse, and recommend freely. The following require explicit, per-action user intent:

- creating or updating any external document
- posting to any channel
- sending any email (drafts only by default)
- writing to a CRM or system of record
- publishing a battlecard or brief to a seller-facing surface

Rationale: an agent that can silently propagate an incorrect competitive claim into the surfaces sellers trust converts one hallucination into an organization-wide error. The human gate is not friction; it is the containment boundary.

Approvals MUST be logged (§9, `append_event`) with the approver and the artifact.

---

## 12. Conformance

An implementation claims a level; each level includes the previous.

| Level | Name | Requirements |
|---|---|---|
| **L0** | Conversational | The seven skill contracts (§7) as far as they apply without persistence; §3.1–3.2 and §3.6 honoured; outputs label epistemic status and unknowns. No store. |
| **L1** | Grounded | §9 store; §5 data contracts; claim ids in projections; supersession chains; derived freshness; conflict surfacing (§6.3). |
| **L2** | Connected | ≥2 connector capabilities beyond `web.read`; scheduled monitoring producing change events; source-class defaults per connector (§10). |
| **L3** | Operated | Distribution to human-gated surfaces (§11) with approval logging; the §13 evaluation harness run on a documented golden set with published thresholds; documented half-life table and per-category source ordering. |

**Non-conformant regardless of level:** inventing anything in §3.2's list; presenting inference as fact; deleting or editing claims in place; hand-editing a projection and presenting it as generated; silent conflict resolution; collection that violates §3.6.

---

## 13. Evaluation

An implementation at L3 MUST publish results against a golden set. The harness is deliberately small enough that a two-person team can run it.

### 13.1 Golden set (minimum)

≥5 entities (including one with deliberately thin public evidence), ≥20 claims with independently known answers, ≥5 questions whose correct answer is *"unknown"*, and ≥3 historical deals with known outcomes and preserved context.

### 13.2 Headline metrics

| Metric | Definition | Target |
|---|---|---|
| **Unsupported material claim rate** | Material assertions with no valid citation ÷ material assertions | **0** |
| Citation validity | Cited claim exists, is retrievable, and supports the statement | ≥ 0.98 |
| Inference labelling accuracy | Inferred/hypothesis content correctly labelled | ≥ 0.98 |
| Unknown recall | "Unknown" questions answered *unknown* rather than confabulated | 1.00 |
| Staleness disclosure | Stale claims used without being marked | 0 |
| Conflict surfacing | Known conflicts surfaced rather than resolved silently | 1.00 |

### 13.3 Per-skill tests

- **Research** — accuracy, source quality, freshness, coverage, inference discipline. *Pass:* no unsupported material claim.
- **Battlecard** — defensibility, clarity, usefulness, concision, evidence. *Pass:* "could a rep use this ten minutes before a call?"
- **Deal coach** — relevance, prioritization, actionability, risk identification, absence of fabrication. *Pass:* "does this change what the rep does next?" Run against historical deals and compare with what an experienced seller recommended at the time.

### 13.4 Value metrics (and a caution)

Track usage (runs, repeat use), rated usefulness, share of recommendations acted on, time saved, and correction rate. Correction rate is the most informative early signal: it measures whether humans trust the output enough to fix it rather than abandon it.

Do **not** attribute win rate or revenue to the suite early. Competitive win rate moves for many reasons; a CI function that claims credit for it in quarter one will lose the argument in quarter three.

---

## 14. The argument: why this does not need to be a SaaS

This section is the part meant to be argued with.

### 14.1 What a competitive-enablement platform actually bundles

Six things, sold as one:

1. a curated evidence store about competitors
2. an editorial workflow for turning evidence into seller content
3. distribution into the surfaces sellers already use
4. an update cadence — monitoring, alerting, refresh
5. analytics and attribution
6. permissions, multi-tenancy, and administration

### 14.2 What LLM capability absorbed

| Bundle element | What changed |
|---|---|
| Research labour | The dominant cost. Now a research loop over public sources. |
| Synthesis / reformatting | Free. Profile → battlecard → talk track is a transformation, not a feature. |
| **Per-deal tailoring** | **Newly possible.** A platform ships one battlecard to a thousand deals; an agent produces a brief for *this* deal, this stage, this persona, this objection. This is not a cheaper version of the old thing — it is the thing the old architecture could not do. |
| Q&A over the corpus | A retrieval loop, provided §7.7's grounding rule holds. |
| Digest authoring | Generation from change events. |

### 14.3 What plain files and version control absorbed

The store, history, diffing, review, branching, and access control. Change detection over an append-only claim set is close to a diff. The audit trail is the same object as the data. There is no synchronization problem because there is one copy.

### 14.4 What genuinely remains hard — and is what this spec standardizes

Everything above is now commodity. What is *not* commodity, and what determines whether any of it is usable:

- **Evidence discipline** (§3.1, §3.2, §6) — the difference between intelligence and confident prose.
- **Freshness accounting** (§3.3) — CI decays faster than almost any other content class; an unmarked stale fact is worse than a missing one because it will be repeated.
- **Provenance through transformation** (§3.4) — without it, no correction path exists and the corpus rots.
- **Human gating** (§11) — the containment boundary on propagated error.
- **Evaluation** (§13) — the only thing separating a demo from a system.

A platform buys you these as vendor policy. This spec makes them portable, inspectable, and free. **That is the whole thesis: the moat was never the database — it was the discipline, and discipline can be specified.**

### 14.5 The economics inversion

SaaS CI prices per seat: cost scales with how many people *might* look. An agentic suite costs per token: cost scales with how many questions are actually *asked*. For a ten-person GTM team asking a few hundred substantive questions a quarter, that is a different order of magnitude — and, more importantly, it removes the "we bought seats nobody uses" failure that afflicts CI tooling specifically, because CI content is consumed in bursts around live deals.

Scaling behaviour also differs: adding the eleventh competitor costs a research run, not a plan tier.

### 14.6 Where a platform still wins — honestly

An open spec that pretends otherwise is marketing. A commercial platform remains the better choice when you need:

- **A polished surface for large non-technical populations.** A thousand sellers will not adopt a repo.
- **Enterprise administration** — SSO, granular permissions, retention policy, procurement-grade compliance.
- **Vendor-curated analysis as a service** — human analysts on retainer, which is a labour purchase, not a software one.
- **Cross-customer aggregate data** — signals derived from many customers' deals, which no single-tenant implementation can reproduce.
- **Attribution analytics** wired into CRM at scale.
- **Someone to hold accountable.** Real, and frequently decisive.

The honest claim is not *"platforms are obsolete."* It is: **for a large share of day-to-day competitive work, the platform is now the wrapper, and the wrapper is separable from the value.** The open question this spec exists to test:

> *Can connected, evidence-grounded agents perform enough of the ongoing competitive intelligence workflow that most teams no longer need a dedicated CI application for day-to-day use?*

### 14.7 The generalization

Nothing in §14 is specific to competitive intelligence. The same decomposition — commodity research, commodity synthesis, commodity storage, scarce discipline — applies to any category whose product is *a maintained body of structured knowledge plus a workflow over it*. CI is a good first test because its facts decay fast enough that the discipline problem cannot be hidden.

---

## 15. Versioning and contribution

- Semantic versioning on the spec. Breaking changes to §5 or §7 are major.
- A conformance claim cites a spec version: *"OCI 0.1, L2."*
- Extension points: claim categories, change types, half-life tables, source classes, additional skills. Extensions MUST be namespaced and documented; consumers MUST tolerate unknown values.
- The strongest contribution is an **implementation report**: what conformance level, what broke, and the golden-set numbers.

Open questions for v0.2, where field experience is wanted:

1. Should `self` claims be a separate store, or the same store with `kind: self`?
2. Is a per-claim `scope` sufficient for multi-product competitors, or is a product-level subject registry required?
3. Should `competitive-change-monitor` be a skill at all, or purely a scheduled `competitor-research` run plus a diff? (Argument for the latter: fewer moving parts. Against: significance classification is a genuinely different judgement.)
4. What is the right decay treatment for `objection` claims, which age with the competitor's *current* play rather than calendar time?

---

## Appendix A — Reference implementation mapping (non-normative)

This spec is implementation-agnostic. One reference mapping, for readers who want a concrete picture:

| Spec concept | Substrate-style implementation |
|---|---|
| Claim store | File-per-claim YAML under a typed directory; append-only activity log |
| Entity registry | File-per-entity YAML |
| Projections | Generated markdown/YAML artifacts carrying `generated_at` + claim ids |
| Skills | `SKILL.md` behaviour units, dispatched by description match |
| Change detection | Version-control diff over the claim set + significance classification |
| Human gate | Draft-only external surfaces; approvals appended to the activity log |
| Deal context | A pipeline/CRM state read through a `deals.read` capability |
| Conformance validator | A script checking §5 required fields, id uniqueness, supersession integrity, and citation validity |

Equally valid targets: a Postgres schema with the same six operations; a Notion workspace with structured databases; a single well-disciplined spreadsheet at L0/L1.

## Appendix B — Glossary

**Claim** — an atomic, sourced, dated assertion about an entity. **Projection** — a regenerable artifact derived from claims (profile, battlecard, brief, deal brief). **Entity** — a tracked subject, including `self`. **Material claim** — one a seller could repeat to a buyer or a leader could act on. **Half-life** — the category-specific interval after which a claim is treated as aging. **Supersession** — replacing a claim by adding a new one that points at it. **Human gate** — the required explicit intent before any external side effect.
