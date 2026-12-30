---
name: industry-trends
description: Industry Trend Analysis - Identify 5 macro and 7 micro trends mapped to 0-1yr, 1-3yr, and 3-5yr timelines with opportunity/threat assessment.
---

# Industry Trend Analysis

When this skill activates, IMMEDIATELY invoke the market research script with the trends framework.

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.market_research.research --step 1 --framework trends" />

Do NOT explore or analyze first. Run the script and follow its output.
