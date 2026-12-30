# Snapshot Schema

Snapshots are immutable JSON files. Never overwrite a historical snapshot after using it in a comparison.

## Required structure

```json
{
  "meta": {
    "schema_version": "1.0",
    "watchlist_id": "agency-portals",
    "captured_at": "2026-08-04T10:00:00Z",
    "language": "en"
  },
  "context": {
    "startup": "OrbitDesk",
    "decision": "Monitor movement toward larger agencies"
  },
  "competitors": [],
  "evidence": [],
  "coverage": []
}
```

## Competitor record

```json
{
  "id": "clientflow",
  "name": "ClientFlow",
  "category": "direct",
  "domain": "https://clientflow.example",
  "identities": {
    "x_handles": ["clientflow"],
    "github_orgs": ["clientflow"]
  },
  "signals": [
    {
      "key": "pricing:pro:monthly-usd",
      "category": "pricing",
      "label": "Pro monthly price",
      "normalized_value": 49,
      "display_value": "$49/month",
      "evidence_ids": ["E-101"],
      "confidence": "high"
    }
  ]
}
```

## Evidence record

Required fields:

- `id`
- `competitor_id`
- `source_type`
- `authority`
- `url`
- `captured_at`
- `title`
- `observation`
- `access_status`

Optional fields:

- `published_at`
- `author`
- `excerpt`
- `original_language`
- `english_translation`
- `content_hash`
- `corroborates`
- `duplicate_of`

## Coverage record

```json
{
  "competitor_id": "clientflow",
  "source_group": "public_social",
  "status": "partial",
  "checked_at": "2026-08-04T10:00:00Z",
  "notes": "Official X account available; replies search blocked"
}
```

## Snapshot rules

- Use ISO 8601 timestamps.
- Keep competitor and evidence IDs stable within the watchlist.
- Keep signal keys stable across snapshots.
- Store numbers, booleans, arrays, and normalized enums as typed JSON values.
- Store display text separately.
- Do not store credentials, cookies, private messages, or login-gated content.
