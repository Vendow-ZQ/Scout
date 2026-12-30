---
name: customer-journey
description: Customer Journey Mapping - Document awareness through churn stages with customer emotions, touchpoints, friction points, and optimization opportunities.
---

# Customer Journey Mapping

When this skill activates, IMMEDIATELY invoke the market research script with the journey framework.

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.market_research.research --step 1 --framework journey" />

Do NOT explore or analyze first. Run the script and follow its output.
