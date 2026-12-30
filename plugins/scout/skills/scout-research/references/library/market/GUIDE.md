---
name: market-research
description: McKinsey-level market research with 12 strategic frameworks. Run all or select specific frameworks for product market research, competitive analysis, and strategic planning.
---

# Market Research

When this skill activates, IMMEDIATELY invoke the script. The script IS the workflow.

Invoke:

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.market_research.research --step 1" />

## Arguments

| Argument      | Required | Default | Description                                                                                                                                                                                    |
| ------------- | -------- | ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--step`      | Yes      | None    | The workflow step to execute (1-5)                                                                                                                                                             |
| `--framework` | No       | `all`   | Which framework to run. Choices: `all`, `market-sizing`, `competitive`, `personas`, `trends`, `swot-porters`, `pricing`, `gtm`, `journey`, `financial`, `risk`, `market-entry`, `executive`    |
| `--product`   | No       | None    | Product name or description to research                                                                                                                                                        |

Do NOT explore or analyze first. Run the script and follow its output.
