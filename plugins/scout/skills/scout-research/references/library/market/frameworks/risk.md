---
name: risk-assessment
description: Risk Assessment & Scenario Planning - Identify 15 risks across 5 categories with probability/impact ratings, mitigation, and contingency plans.
---

# Risk Assessment & Scenario Planning

When this skill activates, IMMEDIATELY invoke the market research script with the risk framework.

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.market_research.research --step 1 --framework risk" />

Do NOT explore or analyze first. Run the script and follow its output.
