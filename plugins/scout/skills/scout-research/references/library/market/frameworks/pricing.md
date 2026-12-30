---
name: pricing-analysis
description: Pricing Strategy Analysis - Audit competitor pricing, calculate value-based and cost-plus models, design 3-tier offerings with revenue projections.
---

# Pricing Strategy Analysis

When this skill activates, IMMEDIATELY invoke the market research script with the pricing framework.

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.market_research.research --step 1 --framework pricing" />

Do NOT explore or analyze first. Run the script and follow its output.
