---
name: go-to-market
description: Go-To-Market Strategy - Phase launches across 60 pre-launch days, week 1 launch, 90 post-launch days with channel ranking by ROI.
---

# Go-To-Market Strategy

When this skill activates, IMMEDIATELY invoke the market research script with the gtm framework.

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.market_research.research --step 1 --framework gtm" />

Do NOT explore or analyze first. Run the script and follow its output.
