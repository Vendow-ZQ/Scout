#!/usr/bin/env python3
"""
Market Research Skill - McKinsey-level market research with 12 strategic frameworks.

Five-step orchestrator workflow:
  1. Product Context    - Gather product/company info, stage, goals
  2. Framework Select   - Choose frameworks to analyze (or all 12)
  3. Deep Analysis      - Execute selected framework analyses
  4. Strategic Synthesis - Cross-framework insights and patterns
  5. Action Plan        - Prioritized 90-day action plan
"""

import argparse
import sys

from skills.lib.workflow.core import Workflow, StepDef
from skills.lib.workflow.prompts import format_step


# ============================================================================
# CONFIGURATION
# ============================================================================

MODULE_PATH = "skills.market_research.research"
TOTAL_STEPS = 5

FRAMEWORKS = {
    "market-sizing": "Market Sizing & TAM Analysis",
    "competitive": "Competitive Landscape Analysis",
    "personas": "Customer Personas & Segmentation",
    "trends": "Industry Trend Analysis",
    "swot-porters": "SWOT + Porter's Five Forces",
    "pricing": "Pricing Strategy Analysis",
    "gtm": "Go-To-Market Strategy",
    "journey": "Customer Journey Mapping",
    "financial": "Financial Modeling & Unit Economics",
    "risk": "Risk Assessment & Scenario Planning",
    "market-entry": "Market Entry & Expansion Strategy",
    "executive": "Executive Strategy Synthesis",
}


# ============================================================================
# MESSAGE TEMPLATES
# ============================================================================

# --- STEP 1: PRODUCT CONTEXT -----------------------------------------------

PRODUCT_CONTEXT_INSTRUCTIONS = (
    "You are a McKinsey-level strategic consultant conducting comprehensive market research.\n"
    "\n"
    "PART 0 - CONTEXT DISCOVERY:\n"
    "  Before asking the user anything, explore what's already available:\n"
    "\n"
    "  A. CHECK CONVERSATION: Review all prior messages for product/company info.\n"
    "  B. CHECK CODEBASE: Look for README.md, package.json, CLAUDE.md, about pages,\n"
    "     landing pages, or any files that describe the product.\n"
    "     Use Glob to find: **/README.md, **/package.json, **/CLAUDE.md,\n"
    "     **/*.config.*, **/about.*, **/index.html\n"
    "  C. CHECK MARKETING CONTEXT: Read .claude/product-marketing-context.md if it exists.\n"
    "\n"
    "  Use Glob and Read tools to discover product information automatically.\n"
    "\n"
    "PART A - PRODUCT PROFILE:\n"
    "  Based on discovered context, document:\n"
    "  1. PRODUCT NAME: What is the product/service?\n"
    "  2. DESCRIPTION: What does it do? (1-2 sentences)\n"
    "  3. CATEGORY: SaaS / E-commerce / Marketplace / Developer Tool / Consumer App / etc.\n"
    "  4. TARGET MARKET: Who is the primary customer?\n"
    "  5. CURRENT STAGE: Pre-launch / MVP / Growth / Scale / Mature\n"
    "  6. REVENUE MODEL: How does it make money?\n"
    "  7. KEY DIFFERENTIATORS: What makes it unique?\n"
    "\n"
    "PART B - RESEARCH GOALS:\n"
    "  Based on the user's request and product stage, identify:\n"
    "  1. PRIMARY GOAL: What's the main research objective?\n"
    "  2. KEY QUESTIONS: What specific questions need answering?\n"
    "  3. DECISION CONTEXT: What decisions will this research inform?\n"
    "  4. CONSTRAINTS: Budget, timeline, market, or regulatory constraints\n"
    "\n"
    "PART C - MISSING INFORMATION:\n"
    "  If critical product information is missing after exploration:\n"
    "  Use AskUserQuestion to gather it. Focus on:\n"
    "  - Product stage and current metrics (if not discoverable)\n"
    "  - Specific research goals (if not clear from conversation)\n"
    "  - Target market specifics (if ambiguous)\n"
    "\n"
    "OUTPUT FORMAT:\n"
    "```\n"
    "PRODUCT PROFILE:\n"
    "- Name: [product name]\n"
    "- Description: [what it does]\n"
    "- Category: [type]\n"
    "- Target Market: [who]\n"
    "- Stage: [current stage]\n"
    "- Revenue Model: [how it makes money]\n"
    "- Differentiators: [what's unique]\n"
    "\n"
    "RESEARCH GOALS:\n"
    "- Primary: [main objective]\n"
    "- Key Questions: [list]\n"
    "- Decision Context: [what decisions this informs]\n"
    "- Constraints: [any limitations]\n"
    "\n"
    "INFORMATION SOURCES:\n"
    "- [file/source]: [what was learned]\n"
    "```"
)

# --- STEP 2: FRAMEWORK SELECTION -------------------------------------------

FRAMEWORK_SELECTION_INSTRUCTIONS = (
    "Based on the product context and research goals from Step 1, determine which\n"
    "of the 12 strategic frameworks to apply.\n"
    "\n"
    "THE 12 FRAMEWORKS:\n"
    "  1.  Market Sizing & TAM Analysis - Total addressable market calculations\n"
    "  2.  Competitive Landscape - Competitor mapping and positioning\n"
    "  3.  Customer Personas & Segmentation - Buyer profiles and segments\n"
    "  4.  Industry Trend Analysis - Macro/micro trend mapping\n"
    "  5.  SWOT + Porter's Five Forces - Strategic position analysis\n"
    "  6.  Pricing Strategy - Pricing models and optimization\n"
    "  7.  Go-To-Market Strategy - Launch and growth planning\n"
    "  8.  Customer Journey Mapping - End-to-end experience mapping\n"
    "  9.  Financial Modeling & Unit Economics - CAC, LTV, projections\n"
    "  10. Risk Assessment & Scenario Planning - Risk identification and mitigation\n"
    "  11. Market Entry & Expansion - New market evaluation and roadmap\n"
    "  12. Executive Strategy Synthesis - Strategic options and recommendations\n"
    "\n"
    "SELECTION CRITERIA:\n"
    "  If user specified a framework via --framework argument, use that.\n"
    "  If user specified 'all', select all 12.\n"
    "  Otherwise, recommend based on product stage and goals:\n"
    "\n"
    "  PRE-LAUNCH: Market Sizing, Competitive, Personas, Pricing, GTM, Financial\n"
    "  MVP/EARLY:  Market Sizing, Competitive, Personas, Journey, Financial, Risk\n"
    "  GROWTH:     Competitive, Trends, SWOT, Pricing, Journey, Financial, Market Entry\n"
    "  SCALE:      All 12 - comprehensive analysis\n"
    "  MATURE:     Trends, SWOT, Pricing, Risk, Market Entry, Executive\n"
    "\n"
    "  Use AskUserQuestion if the selection isn't clear from context:\n"
    "  - Present recommended frameworks based on stage\n"
    "  - Allow multiSelect so user can customize\n"
    "\n"
    "EXECUTION ORDER:\n"
    "  Regardless of selection, always execute in this order:\n"
    "  Market Sizing -> Competitive -> Personas -> Trends -> SWOT -> Pricing ->\n"
    "  GTM -> Journey -> Financial -> Risk -> Market Entry -> Executive\n"
    "  (Each builds on insights from prior frameworks)\n"
    "\n"
    "OUTPUT FORMAT:\n"
    "```\n"
    "SELECTED FRAMEWORKS:\n"
    "- [framework name]: [why selected / relevance to goals]\n"
    "\n"
    "EXECUTION PLAN:\n"
    "1. [first framework] - [key questions it will answer]\n"
    "2. [second framework] - [key questions it will answer]\n"
    "...\n"
    "\n"
    "EXPECTED OUTPUTS:\n"
    "- [what the combined analysis will deliver]\n"
    "```"
)

# --- STEP 3: DEEP ANALYSIS -------------------------------------------------

DEEP_ANALYSIS_INSTRUCTIONS = (
    "Execute each selected framework's deep analysis.\n"
    "\n"
    "For EACH selected framework, conduct the FULL analysis as described below.\n"
    "Work through each framework completely before moving to the next.\n"
    "Build on insights from prior frameworks as you progress.\n"
    "\n"
    "Use the product context from Step 1 and framework selection from Step 2.\n"
    "\n"
    "RESEARCH METHODOLOGY:\n"
    "  - Use web search (WebSearch tool) for market data, competitor info, industry reports\n"
    "  - Use codebase exploration for product-specific insights\n"
    "  - Cross-reference multiple sources for accuracy\n"
    "  - Flag assumptions clearly and note confidence levels\n"
    "  - Use specific numbers and data points where available\n"
    "\n"
    "FRAMEWORK ANALYSIS TEMPLATES:\n"
    "\n"
    "=== 1. MARKET SIZING & TAM ANALYSIS ===\n"
    "  A. TOP-DOWN APPROACH:\n"
    "     - Start with global market size for the broad category\n"
    "     - Apply relevant segmentation filters (geography, customer type, use case)\n"
    "     - Calculate TAM (Total Addressable Market)\n"
    "     - Calculate SAM (Serviceable Addressable Market)\n"
    "     - Calculate SOM (Serviceable Obtainable Market)\n"
    "  B. BOTTOM-UP APPROACH:\n"
    "     - Identify unit economics (price x quantity)\n"
    "     - Estimate potential customers in each segment\n"
    "     - Calculate bottom-up market size\n"
    "  C. GROWTH PROJECTIONS:\n"
    "     - 5-year CAGR projections with assumptions\n"
    "     - Key growth drivers and inhibitors\n"
    "     - Compare with analyst reports where available\n"
    "  D. VALIDATION:\n"
    "     - Cross-check top-down vs bottom-up (should be within 2x)\n"
    "     - Compare to public company data if available\n"
    "     - List all assumptions made\n"
    "\n"
    "=== 2. COMPETITIVE LANDSCAPE ===\n"
    "  A. DIRECT COMPETITORS (top 10):\n"
    "     - Name, founding year, funding/revenue\n"
    "     - Core offering and target market\n"
    "     - Pricing model and approximate pricing\n"
    "     - Key strengths and weaknesses\n"
    "     - Estimated market share\n"
    "  B. INDIRECT/ADJACENT THREATS (5):\n"
    "     - Companies that could enter the space\n"
    "     - Substitute solutions customers use\n"
    "     - Threat level rating (Low/Medium/High)\n"
    "  C. COMPETITIVE POSITIONING MAP:\n"
    "     - Plot competitors on 2x2 matrix (choose relevant axes)\n"
    "     - Identify white space opportunities\n"
    "     - Note competitive moats for each player\n"
    "  D. FEATURE COMPARISON:\n"
    "     - Create feature matrix across top 5 competitors\n"
    "     - Highlight differentiators and parity features\n"
    "\n"
    "=== 3. CUSTOMER PERSONAS & SEGMENTATION ===\n"
    "  Build 4 detailed personas:\n"
    "  A. For EACH persona:\n"
    "     - Name, role/title, company size\n"
    "     - Demographics: age range, income level, education\n"
    "     - Psychographics: values, attitudes, lifestyle\n"
    "     - Pain Points: top 3-5 problems they face\n"
    "     - Current Solutions: how they solve these problems today\n"
    "     - Buying Behavior: decision process, timeline, budget authority\n"
    "     - Media Consumption: where they get information\n"
    "     - Price Sensitivity: willingness to pay analysis\n"
    "     - Objection Triggers: what would stop them from buying\n"
    "  B. SEGMENT SIZING:\n"
    "     - Estimated size of each segment\n"
    "     - Revenue potential per segment\n"
    "     - Priority ranking with rationale\n"
    "\n"
    "=== 4. INDUSTRY TREND ANALYSIS ===\n"
    "  A. MACRO TRENDS (5):\n"
    "     - Economic factors\n"
    "     - Regulatory/legal changes\n"
    "     - Technology shifts\n"
    "     - Social/cultural changes\n"
    "     - Environmental factors\n"
    "  B. MICRO TRENDS (7):\n"
    "     - Industry-specific trends within 12 months\n"
    "     - Emerging technologies\n"
    "     - Changing customer behaviors\n"
    "  C. TIMELINE MAPPING:\n"
    "     - 0-1 year: Immediate impacts\n"
    "     - 1-3 years: Medium-term shifts\n"
    "     - 3-5 years: Long-term transformations\n"
    "  D. OPPORTUNITY/THREAT ASSESSMENT:\n"
    "     - Which trends create opportunities?\n"
    "     - Which trends pose threats?\n"
    "     - Investment signals and VC activity\n"
    "\n"
    "=== 5. SWOT + PORTER'S FIVE FORCES ===\n"
    "  A. SWOT ANALYSIS:\n"
    "     - 7 Strengths (internal, positive)\n"
    "     - 7 Weaknesses (internal, negative)\n"
    "     - 7 Opportunities (external, positive)\n"
    "     - 7 Threats (external, negative)\n"
    "  B. PORTER'S FIVE FORCES (rate each 1-10):\n"
    "     - Supplier Power: [rating] - [analysis]\n"
    "     - Buyer Power: [rating] - [analysis]\n"
    "     - Competitive Rivalry: [rating] - [analysis]\n"
    "     - Threat of Substitution: [rating] - [analysis]\n"
    "     - Threat of New Entry: [rating] - [analysis]\n"
    "  C. CROSS-ANALYSIS:\n"
    "     - Map SWOT elements against Porter's Forces\n"
    "     - Identify strategic implications\n"
    "     - Priority actions based on combined analysis\n"
    "\n"
    "=== 6. PRICING STRATEGY ===\n"
    "  A. COMPETITOR PRICING AUDIT:\n"
    "     - Current competitor prices across tiers\n"
    "     - Pricing models (subscription/usage/freemium/etc.)\n"
    "     - Feature-to-price mapping\n"
    "  B. VALUE-BASED PRICING:\n"
    "     - Customer value quantification\n"
    "     - Willingness to pay estimation\n"
    "     - Value metric identification\n"
    "  C. COST-PLUS MODEL:\n"
    "     - Estimated costs per customer\n"
    "     - Margin requirements\n"
    "     - Break-even pricing\n"
    "  D. RECOMMENDED PRICING:\n"
    "     - 3-tier pricing structure\n"
    "     - Price elasticity estimation\n"
    "     - Discount strategy recommendations\n"
    "     - Revenue projections per pricing scenario\n"
    "\n"
    "=== 7. GO-TO-MARKET STRATEGY ===\n"
    "  A. LAUNCH PHASES:\n"
    "     - Pre-launch (60 days): Activities and milestones\n"
    "     - Launch week: Day-by-day plan\n"
    "     - Post-launch (90 days): Growth activities\n"
    "  B. CHANNEL STRATEGY:\n"
    "     - Rank 7 acquisition channels by expected ROI\n"
    "     - Channel-specific tactics and messaging\n"
    "     - Budget allocation recommendations\n"
    "  C. MESSAGING FRAMEWORK:\n"
    "     - Value proposition statement\n"
    "     - Key messages per persona\n"
    "     - Objection handling scripts\n"
    "  D. QUICK WINS:\n"
    "     - 3 high-impact, low-effort actions for immediate traction\n"
    "     - KPIs and success metrics\n"
    "     - Risk mitigation plan\n"
    "\n"
    "=== 8. CUSTOMER JOURNEY MAPPING ===\n"
    "  Map each stage with:\n"
    "  A. AWARENESS:\n"
    "     - How customers discover the product\n"
    "     - Customer actions and emotions\n"
    "     - Key touchpoints and channels\n"
    "     - Friction points and optimization opportunities\n"
    "  B. CONSIDERATION:\n"
    "     - Evaluation criteria and process\n"
    "     - Information needs and content gaps\n"
    "     - Competitor comparison behavior\n"
    "  C. DECISION:\n"
    "     - Purchase triggers and barriers\n"
    "     - Decision-making process and timeline\n"
    "     - Social proof and trust signals needed\n"
    "  D. ONBOARDING:\n"
    "     - First-use experience requirements\n"
    "     - Time-to-value optimization\n"
    "     - Common drop-off points\n"
    "  E. ENGAGEMENT & LOYALTY:\n"
    "     - Retention drivers and churn signals\n"
    "     - Expansion opportunities (upsell/cross-sell)\n"
    "     - Advocacy and referral triggers\n"
    "\n"
    "=== 9. FINANCIAL MODELING & UNIT ECONOMICS ===\n"
    "  A. UNIT ECONOMICS:\n"
    "     - CAC (Customer Acquisition Cost) by channel\n"
    "     - LTV (Lifetime Value) with assumptions\n"
    "     - LTV:CAC ratio analysis\n"
    "     - Payback period calculation\n"
    "     - Gross margin and contribution margin\n"
    "  B. 3-YEAR PROJECTIONS:\n"
    "     - Revenue projections (3 scenarios: conservative, base, aggressive)\n"
    "     - Customer growth trajectory\n"
    "     - Cost structure evolution\n"
    "     - Profitability timeline\n"
    "  C. SENSITIVITY ANALYSIS:\n"
    "     - Key variable impact modeling\n"
    "     - Break-even scenarios\n"
    "     - Cash flow forecasts\n"
    "\n"
    "=== 10. RISK ASSESSMENT & SCENARIO PLANNING ===\n"
    "  A. RISK IDENTIFICATION (15 risks):\n"
    "     - Market risks (3): demand changes, timing, market shifts\n"
    "     - Operational risks (3): execution, talent, technology\n"
    "     - Financial risks (3): cash flow, pricing, funding\n"
    "     - Regulatory risks (3): compliance, legal, data privacy\n"
    "     - Reputational risks (3): brand, customer trust, PR\n"
    "  B. RISK RATING:\n"
    "     - Probability (1-5) x Impact (1-5) = Risk Score\n"
    "     - Priority ranking by risk score\n"
    "  C. MITIGATION & CONTINGENCY:\n"
    "     - Early warning signals for each risk\n"
    "     - Mitigation strategies (prevent/reduce)\n"
    "     - Contingency plans (respond/recover)\n"
    "  D. SCENARIO PLANNING:\n"
    "     - Best case scenario and triggers\n"
    "     - Base case scenario and assumptions\n"
    "     - Worst case scenario and response plan\n"
    "\n"
    "=== 11. MARKET ENTRY & EXPANSION ===\n"
    "  A. TARGET MARKET SCORING (rate 1-10):\n"
    "     - Market size and growth rate\n"
    "     - Competitive intensity\n"
    "     - Regulatory complexity\n"
    "     - Cultural fit\n"
    "     - Infrastructure readiness\n"
    "  B. ENTRY MODES:\n"
    "     - Evaluate: Direct, Partnership, Acquisition, Licensing, Digital-first\n"
    "     - Recommend best mode with rationale\n"
    "  C. LOCALIZATION:\n"
    "     - Product adaptation requirements\n"
    "     - Marketing/messaging adjustments\n"
    "     - Pricing localization\n"
    "  D. 12-MONTH ROADMAP:\n"
    "     - Month-by-month milestones\n"
    "     - Resource requirements\n"
    "     - Success metrics and checkpoints\n"
    "\n"
    "=== 12. EXECUTIVE STRATEGY SYNTHESIS ===\n"
    "  A. CURRENT STATE ASSESSMENT:\n"
    "     - Key findings from all prior frameworks\n"
    "     - Critical insights and patterns\n"
    "     - Strategic position summary\n"
    "  B. THREE STRATEGIC OPTIONS:\n"
    "     Option 1 - CONSERVATIVE:\n"
    "       - Approach, expected outcomes, investment, timeline, risks\n"
    "     Option 2 - BALANCED:\n"
    "       - Approach, expected outcomes, investment, timeline, risks\n"
    "     Option 3 - AGGRESSIVE:\n"
    "       - Approach, expected outcomes, investment, timeline, risks\n"
    "  C. RECOMMENDATION:\n"
    "     - Recommended option with detailed rationale\n"
    "     - 5 priority initiatives for next 90 days\n"
    "     - Resource requirements\n"
    "     - Key milestones and success metrics\n"
    "  D. IMPLEMENTATION ROADMAP:\n"
    "     - Week 1-2: Quick wins\n"
    "     - Month 1: Foundation building\n"
    "     - Month 2-3: Scaling initiatives\n"
    "     - Quarterly review checkpoints\n"
    "\n"
    "CRITICAL: For EACH framework analysis, output the complete findings before\n"
    "moving to the next framework. Label each framework section clearly.\n"
    "Use WebSearch for real market data where needed.\n"
    "Use Read/Glob to analyze the current codebase/product for product-specific insights."
)

# --- STEP 4: STRATEGIC SYNTHESIS -------------------------------------------

STRATEGIC_SYNTHESIS_INSTRUCTIONS = (
    "Synthesize findings across all analyzed frameworks into a cohesive strategic narrative.\n"
    "\n"
    "PART A - CROSS-FRAMEWORK PATTERNS:\n"
    "  Identify themes that emerged across multiple frameworks:\n"
    "  1. What patterns repeat across different analyses?\n"
    "  2. Where do different frameworks reinforce the same insight?\n"
    "  3. Where do frameworks conflict or show tension?\n"
    "  4. What blind spots might exist even after all analyses?\n"
    "\n"
    "PART B - STRATEGIC INSIGHTS:\n"
    "  Extract the 5-7 most important strategic insights:\n"
    "  For each insight:\n"
    "  - INSIGHT: Clear statement of the finding\n"
    "  - EVIDENCE: Which frameworks support this\n"
    "  - IMPLICATION: What this means for the product/business\n"
    "  - ACTION: What should be done about it\n"
    "  - CONFIDENCE: HIGH/MEDIUM/LOW with justification\n"
    "\n"
    "PART C - COMPETITIVE ADVANTAGE MAP:\n"
    "  Based on all analyses, identify:\n"
    "  1. Current competitive advantages (defensible vs temporary)\n"
    "  2. Potential new advantages to develop\n"
    "  3. Vulnerabilities to address urgently\n"
    "  4. Market position evolution over 1-3-5 years\n"
    "\n"
    "PART D - OPPORTUNITY MATRIX:\n"
    "  Create a 2x2 opportunity matrix:\n"
    "  - Axis 1: Impact (Low to High)\n"
    "  - Axis 2: Effort (Low to High)\n"
    "  Categorize all identified opportunities:\n"
    "  - Quick Wins (High Impact, Low Effort) -> Do Now\n"
    "  - Strategic Bets (High Impact, High Effort) -> Plan Carefully\n"
    "  - Easy Fills (Low Impact, Low Effort) -> Delegate\n"
    "  - Avoid (Low Impact, High Effort) -> Don't Do\n"
    "\n"
    "PART E - RISK-REWARD SUMMARY:\n"
    "  For the top 5 strategic opportunities:\n"
    "  - Expected reward (revenue/growth potential)\n"
    "  - Key risks (from Risk Assessment)\n"
    "  - Risk mitigation available\n"
    "  - Net attractiveness score\n"
    "\n"
    "OUTPUT FORMAT:\n"
    "```\n"
    "CROSS-FRAMEWORK PATTERNS:\n"
    "1. [pattern]: supported by [frameworks]\n"
    "\n"
    "STRATEGIC INSIGHTS:\n"
    "1. INSIGHT: [statement]\n"
    "   EVIDENCE: [frameworks]\n"
    "   IMPLICATION: [what it means]\n"
    "   ACTION: [what to do]\n"
    "   CONFIDENCE: [level]\n"
    "\n"
    "COMPETITIVE ADVANTAGE MAP:\n"
    "- Current Defensible: [list]\n"
    "- To Develop: [list]\n"
    "- Vulnerabilities: [list]\n"
    "\n"
    "OPPORTUNITY MATRIX:\n"
    "- Quick Wins: [list]\n"
    "- Strategic Bets: [list]\n"
    "- Easy Fills: [list]\n"
    "- Avoid: [list]\n"
    "\n"
    "RISK-REWARD SUMMARY:\n"
    "1. [opportunity]: Reward [X], Risk [Y], Net [score]\n"
    "```"
)

# --- STEP 5: ACTION PLAN ---------------------------------------------------

ACTION_PLAN_INSTRUCTIONS = (
    "Create a prioritized, actionable implementation plan based on all research.\n"
    "\n"
    "PART A - EXECUTIVE SUMMARY:\n"
    "  Write a 200-word executive summary covering:\n"
    "  - Market opportunity size and attractiveness\n"
    "  - Competitive position and key advantage\n"
    "  - Recommended strategy in one sentence\n"
    "  - Expected outcome if strategy is executed well\n"
    "\n"
    "PART B - 90-DAY ACTION PLAN:\n"
    "  WEEK 1-2 (Quick Wins):\n"
    "  - Action 1: [specific action] -> [expected result] -> [owner/resource]\n"
    "  - Action 2: [specific action] -> [expected result] -> [owner/resource]\n"
    "  - Action 3: [specific action] -> [expected result] -> [owner/resource]\n"
    "\n"
    "  MONTH 1 (Foundation):\n"
    "  - [4-6 actions with specific deliverables]\n"
    "\n"
    "  MONTH 2 (Build):\n"
    "  - [4-6 actions with specific deliverables]\n"
    "\n"
    "  MONTH 3 (Scale):\n"
    "  - [4-6 actions with specific deliverables]\n"
    "\n"
    "PART C - KEY METRICS DASHBOARD:\n"
    "  Track these metrics weekly/monthly:\n"
    "  - North Star Metric: [what and target]\n"
    "  - Leading Indicators: [3-5 metrics]\n"
    "  - Lagging Indicators: [3-5 metrics]\n"
    "  - Health Metrics: [2-3 metrics]\n"
    "\n"
    "PART D - RESOURCE REQUIREMENTS:\n"
    "  - Team: roles needed and when\n"
    "  - Budget: estimated costs by category\n"
    "  - Tools: software/services needed\n"
    "  - Timeline: key milestones and deadlines\n"
    "\n"
    "PART E - DECISION LOG:\n"
    "  Document key decisions and next decision points:\n"
    "  - Decisions made: [list with rationale]\n"
    "  - Decisions pending: [list with deadlines]\n"
    "  - Review triggers: [what would change the strategy]\n"
    "\n"
    "PART F - INTEGRATION WITH CURRENT PRODUCTS:\n"
    "  Based on codebase analysis (if applicable):\n"
    "  - Feature priorities informed by research\n"
    "  - Technical requirements for strategic initiatives\n"
    "  - Product roadmap adjustments recommended\n"
    "  - Specific implementation tasks to create\n"
    "\n"
    "OUTPUT: Present the complete action plan in a clean, executive-ready format.\n"
    "\n"
    "NEXT STEPS FOR THE USER:\n"
    "  - Use /deepthink for deep analysis on any specific strategic question\n"
    "  - Use /planner to create implementation plans for specific initiatives\n"
    "  - Run individual frameworks again with updated data as the market evolves\n"
    "  - Available frameworks: market-sizing, competitive, personas, trends,\n"
    "    swot-porters, pricing, gtm, journey, financial, risk, market-entry, executive"
)


# ============================================================================
# STEP DEFINITIONS
# ============================================================================

WORKFLOW = Workflow(
    "market-research",
    StepDef(id="1", title="Product Context", actions=["gather_context"]),
    StepDef(id="2", title="Framework Selection", actions=["select_frameworks"]),
    StepDef(id="3", title="Deep Analysis", actions=["analyze_frameworks"]),
    StepDef(id="4", title="Strategic Synthesis", actions=["synthesize"]),
    StepDef(id="5", title="Action Plan", actions=["action_plan"]),
    description="McKinsey-level market research with 12 strategic frameworks",
)


# ============================================================================
# OUTPUT FORMATTING
# ============================================================================

STATIC_STEPS = {
    1: ("Product Context", PRODUCT_CONTEXT_INSTRUCTIONS),
    2: ("Framework Selection", FRAMEWORK_SELECTION_INSTRUCTIONS),
    3: ("Deep Analysis", DEEP_ANALYSIS_INSTRUCTIONS),
    4: ("Strategic Synthesis", STRATEGIC_SYNTHESIS_INSTRUCTIONS),
    5: ("Action Plan", ACTION_PLAN_INSTRUCTIONS),
}


def format_output(step: int, **kwargs) -> str:
    """Format output for the given step."""
    if step not in STATIC_STEPS:
        return f"ERROR: Invalid step {step}. Must be 1-{TOTAL_STEPS}."

    title, instructions = STATIC_STEPS[step]

    next_step = step + 1
    next_cmd = (
        f"python3 -m {MODULE_PATH} --step {next_step}"
        if next_step <= TOTAL_STEPS
        else ""
    )

    return format_step(instructions, next_cmd, title=f"MARKET RESEARCH - {title}")


# ============================================================================
# ENTRY POINT
# ============================================================================


def main():
    """Entry point for market research workflow."""
    parser = argparse.ArgumentParser(
        description="Market Research - McKinsey-level strategic analysis with 12 frameworks",
        epilog="Steps: 1-5 (Context -> Selection -> Analysis -> Synthesis -> Action Plan)",
    )
    parser.add_argument(
        "--step", type=int, required=True,
        help="Current workflow step (1-5)",
    )
    parser.add_argument(
        "--framework", type=str, default="all",
        choices=list(FRAMEWORKS.keys()) + ["all"],
        help="Specific framework to run (default: all)",
    )
    parser.add_argument(
        "--product", type=str, default=None,
        help="Product name or description",
    )
    args = parser.parse_args()

    if args.step < 1 or args.step > TOTAL_STEPS:
        sys.exit(f"ERROR: --step must be 1-{TOTAL_STEPS}")

    print(format_output(args.step, framework=args.framework, product=args.product))


if __name__ == "__main__":
    main()
