# Report Schema

The report generator consumes an analyzed JSON file, not raw research notes.

## Required top-level fields

- `meta`
- `coverage`
- `competitors`
- `changes`
- `evidence`

## Meta

Required:

- `startup`
- `title`
- `language`: `en`
- `mode`
- `generated_at`
- `window`

Optional:

- `watchlist_id`
- `previous_snapshot`
- `current_snapshot`
- `shareability`

## Verdict

- `headline`
- `summary`
- `strongest_confirmed_move`
- `important_weak_signal`
- `dangerous_uncertainty`
- `next_monitoring_step`

## Change

Each change must include:

- `id`
- `competitor_id`
- `category`
- `change_type`
- `headline`
- `before`
- `after`
- `impact_score`
- `score_completeness`
- `impact`
- `confidence`
- `evidence_class`
- `response_lane`
- `evidence_ids`
- `why_it_matters`
- `recommended_response`
- `do_not`

Optional:

- `detected_at`
- `published_at`
- `old_evidence_ids`
- `new_evidence_ids`
- `counter_evidence_ids`
- `uncertainty`

## Theme

- `id`
- `name`
- `statement`
- `competitor_ids`
- `change_ids`
- `confidence`
- `interpretation`
- `counter_evidence`

## Competitor profile

- `id`
- `name`
- `category`
- `domain`
- `positioning`
- `primary_audience`
- `pricing_summary`
- `material_change_count`
- `movement_score`
- `last_checked`

## Coverage

Store one record per competitor and source group with `status`, `checked_at`, and optional `notes`.

## Evidence integrity

- Every referenced evidence ID must exist.
- Every change must cite at least one evidence item.
- A confirmed modification or removal should cite old and new evidence.
- Blocked source URLs must not be presented as opened evidence.
- Search snippets must not appear as primary evidence.
