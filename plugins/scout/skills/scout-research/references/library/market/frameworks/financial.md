---
name: financial-modeling
description: Financial Modeling & Unit Economics - Calculate CAC, LTV, payback periods, margins, and 3-year projections with sensitivity analysis.
---

# Financial Modeling & Unit Economics

When this skill activates, IMMEDIATELY invoke the market research script with the financial framework.

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.market_research.research --step 1 --framework financial" />

Do NOT explore or analyze first. Run the script and follow its output.
