---
name: swot-porters
description: SWOT + Porter's Five Forces - Cross-analyze 7 strengths, weaknesses, opportunities, threats with 5 competitive forces rated 1-10.
---

# SWOT + Porter's Five Forces

When this skill activates, IMMEDIATELY invoke the market research script with the swot-porters framework.

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.market_research.research --step 1 --framework swot-porters" />

Do NOT explore or analyze first. Run the script and follow its output.
