# Source Strategy

## Source order

Research in this order unless the user narrows the scope:

1. **Official product surfaces** — homepage, pricing, features, integrations, docs, changelog, blog, status, customer stories.
2. **Code and distribution** — GitHub organizations, releases, public issues and discussions, npm, PyPI, Docker Hub, app stores, browser extension stores.
3. **Search discovery** — Google or another available search engine, recent news, interviews, podcasts, launch pages, comparison pages.
4. **Public social** — official X accounts, founders, product leaders, public employees, public user replies.
5. **Communities and reviews** — Reddit, Hacker News, Product Hunt, Indie Hackers, public forums, G2, Capterra, Trustpilot.
6. **Company signals** — press releases, partnerships, funding, acquisitions, public job listings, public team pages.
7. **Historical surfaces** — saved local snapshots and accessible public web archives.

## Discovery is not evidence

- A search result points to a possible source. Open the destination before recording an observation.
- A snippet may be outdated, truncated, or assembled from unrelated page text.
- Search result rankings and result counts are not competitive signals.

## Primary and secondary authority

- `official_primary`: company-owned product page, pricing page, documentation, changelog, repository, release, or official account.
- `first_party_person`: public statement by a verified founder or employee. Treat as first-party but not necessarily product availability.
- `independent_primary`: direct user review, public issue, discussion, or community post describing personal experience.
- `secondary`: journalism, analyst coverage, directory, comparison, or syndicated announcement.
- `discovery_only`: snippet, index, aggregator preview, or source that could not be opened.

## Source budgets

Default to a focused scan per competitor:

- 5–8 material official pages
- 1–3 code or package surfaces when relevant
- 3–6 focused search queries
- up to 10 material public social or community items
- 1–3 company-signal surfaces
- previous local snapshot plus one archive source when useful

Expand only when the first pass reveals a material change or identity ambiguity.

## Social and community rules

- Prefer account timelines and focused queries over broad sentiment scraping.
- Record the permalink and posting date.
- De-duplicate reposts, quote-posts repeating the same announcement, and copied launch text.
- Separate company claims from user reactions.
- Treat visible engagement as context, not proof of adoption or market size.

## GitHub rules

- Prefer releases, tags, changelogs, README changes, public roadmaps, public issues, and public discussions.
- Use commits only when they represent a material public change and the repository identity is verified.
- Do not infer product traction from stars or commit volume alone.
- Distinguish open-source availability from hosted-product availability.

## Coverage status

For every source group and competitor record one status:

- `available` — material sources opened successfully.
- `partial` — some sources opened, but important coverage is missing.
- `blocked` — authentication, anti-bot, geographic, paywall, CAPTCHA, or permission barrier.
- `not_found` — focused discovery found no credible surface.
- `not_applicable` — the source group does not apply to the competitor.
