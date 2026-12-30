# Evidence and Confidence

## Keep layers separate

1. **Observation** — directly visible fact from one source.
2. **Change** — comparable difference between reliable old and new observations.
3. **Signal** — observation or change that may matter strategically.
4. **Inference** — analyst interpretation connecting signals.
5. **Recommendation** — proposed response based on relevance, evidence, and uncertainty.

Never collapse these layers into one sentence.

## Evidence classes

- `confirmed_change` — a comparable official or direct source proves the before and after states.
- `corroborated_signal` — at least two independent credible sources support the same movement.
- `unconfirmed_signal` — one credible source suggests a movement without enough confirmation.
- `community_reaction` — public opinion or reported experience; useful but not representative by default.
- `noise` — cosmetic, duplicated, unrelated, transient, or analytically immaterial.

## Confidence labels

- `high` — verified identity, primary source, comparable coverage, exact dates or values, and no material contradiction.
- `medium` — credible evidence with one meaningful limitation such as timing, incomplete coverage, or secondary corroboration.
- `low` — plausible single-source signal, ambiguous timing, partial access, or inference with substantial uncertainty.
- `insufficient` — evidence cannot support the stated conclusion.

## Change requirements

For `modified` or `removed` changes require:

- an old evidence item and a new evidence item, or an explicit new source stating the change
- comparable signal keys
- comparable source coverage
- normalized values that differ materially

For `added` changes require new direct evidence and confirm that the old snapshot covered the relevant source. If it did not, label the item `newly_observed` rather than `added`.

## Counter-evidence

Record evidence that weakens a signal, including:

- unchanged pricing in another region
- documentation still labeling an announced feature as beta
- public issue reports contradicting availability
- a hiring role that predates the supposed strategy shift
- archived pages showing the positioning was not actually new

## Quote integrity

- Preserve short exact excerpts only when needed.
- Keep paraphrases in the observation field, not quotation marks.
- Respect source quotation limits and copyright restrictions.
- Do not merge multiple users into one representative quote.
