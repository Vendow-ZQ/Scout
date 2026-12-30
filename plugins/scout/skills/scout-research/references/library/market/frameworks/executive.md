---
name: executive-synthesis
description: Executive Strategy Synthesis - Present 3 strategic options (conservative, balanced, aggressive) with recommended path and 90-day priority initiatives.
---

# Executive Strategy Synthesis

When this skill activates, IMMEDIATELY invoke the market research script with the executive framework.

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.market_research.research --step 1 --framework executive" />

Do NOT explore or analyze first. Run the script and follow its output.
