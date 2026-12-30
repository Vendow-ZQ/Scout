---
name: customer-personas
description: Customer Personas & Segmentation - Build 4 detailed buyer personas with demographics, psychographics, pain points, buying behavior, and segment sizing.
---

# Customer Personas & Segmentation

When this skill activates, IMMEDIATELY invoke the market research script with the personas framework.

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.market_research.research --step 1 --framework personas" />

Do NOT explore or analyze first. Run the script and follow its output.
