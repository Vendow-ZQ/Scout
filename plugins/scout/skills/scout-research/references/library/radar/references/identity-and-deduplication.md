# Identity and Deduplication

## Resolve identity before collecting evidence

Create a canonical competitor record with:

- stable lowercase ID
- current public name
- canonical product domain
- known former names and aliases
- official X handles
- GitHub organization and verified repositories
- founder or executive names only when needed for public-source monitoring
- product names, package names, and app-store identifiers
- geography and market category

Require at least two matching identity signals before connecting an external account or repository to a competitor. Good pairs include an official-domain link to the account, a repository linked from official docs, or matching verified profile links.

## Avoid entity collisions

- Do not connect sources by company name alone.
- Watch for generic names, regional brands, similarly named open-source projects, acquired products, and founder accounts that discuss unrelated companies.
- Preserve acquired or renamed products as aliases, but keep historical observations attached to the identity valid at the capture date.

## Canonical URLs

Normalize for comparison by:

- removing tracking parameters and fragments
- normalizing trailing slashes
- preferring canonical HTTPS URLs
- retaining meaningful locale, plan, version, and documentation paths
- storing the original opened URL separately

## Evidence deduplication

Treat items as likely duplicates when they share the same underlying announcement, material text, destination, date, and change. Examples:

- official blog post syndicated to multiple news sites
- identical launch copy on X, Product Hunt, and the homepage
- a press release copied by several directories
- the same review quoted on the homepage and review platform

Keep the most authoritative source as the primary evidence and retain other sources as corroboration links.

## Signal keys

Use stable lowercase keys with colon-separated namespaces:

- `pricing:free:availability`
- `pricing:pro:monthly-usd`
- `positioning:primary-audience`
- `positioning:headline`
- `product:assisted-migration:availability`
- `integration:slack:availability`
- `github:javascript-sdk:latest-release`
- `company:enterprise-ae:open-roles`

Do not encode dates or mutable copy in the key. A key must represent the same comparable concept across snapshots.
