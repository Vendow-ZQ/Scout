# Impact Scoring

## Weighted dimensions

Score each material change from 1 to 5. Mark unavailable dimensions `unknown` and report score completeness.

| Dimension | Weight | Question |
| --- | ---: | --- |
| Relevance | 20 | Does this affect the startup's segment, category, or buying decision? |
| Magnitude | 15 | How materially did the competitor change? |
| Strategic proximity | 15 | How directly does this overlap with the startup's position or roadmap? |
| Commercial consequence | 15 | Could this affect willingness to pay, conversion, retention, or sales motion? |
| Persistence | 10 | Is the move likely durable rather than a test or temporary campaign? |
| Evidence strength | 15 | How reliable and corroborated is the underlying evidence? |
| Urgency | 10 | How quickly would delayed learning or action increase risk? |

Convert the weighted result to 0–100 using only known dimensions. Always show completeness.

## Response lanes

- `act` — high relevance, strong evidence, and a reversible or necessary response exists now.
- `investigate` — potentially important but requires customer, product, or market validation.
- `watch` — credible movement without a current response requirement.
- `ignore` — irrelevant, weak, cosmetic, duplicated, or outside the startup's strategy.

## Recommended response types

- customer interview or lost-deal review
- instrument a product or funnel behavior
- update messaging or comparison copy
- improve feature discoverability
- run a pricing or packaging experiment
- fix a product gap already supported by customer evidence
- monitor for confirmation
- take no action

## Guardrails

- High impact does not imply high confidence.
- High confidence does not imply relevance.
- Do not recommend a roadmap change from competitor evidence alone.
- Do not recommend copying a feature without validating the customer problem.
- Include one explicit `do_not` statement for every `act` or `investigate` recommendation.
