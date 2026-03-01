"""
Balance the Books — Municipal Budget Analyst Career Simulation Game
===================================================================
A Streamlit app where players act as a newly hired Budget Analyst for
the fictional city of Riverton, navigating a full budget cycle with
real municipal finance concepts powered by Claude AI narrative.

Structure:
  - CSS injection & theming
  - Game data: decisions, fiscal deltas, glossary
  - Claude API helpers
  - Session state initialization
  - UI: Intro → Decisions (1-6) → Performance Review
"""

import os
import anthropic
import streamlit as st

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG  (must be first Streamlit call)
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Balance the Books | Riverton Budget Simulation",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# CUSTOM CSS  — navy/gold government finance theme
# ─────────────────────────────────────────────────────────────
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ── Root & body ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #0d1b2e;
    color: #e8eaf0;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background-color: #0a1628;
    border-right: 1px solid #1e3050;
}

section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #c9a84c;
}

/* ── Top header bar ── */
.header-bar {
    background: linear-gradient(135deg, #0a1628 0%, #112240 100%);
    border-bottom: 2px solid #c9a84c;
    padding: 14px 24px;
    border-radius: 8px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
}

.header-title {
    font-size: 1.3rem;
    font-weight: 700;
    color: #c9a84c;
    letter-spacing: 0.03em;
}

.header-subtitle {
    font-size: 0.8rem;
    color: #8fa3bf;
    margin-top: 2px;
}

.metric-pill {
    background: #112240;
    border: 1px solid #1e3a5f;
    border-radius: 20px;
    padding: 6px 16px;
    font-size: 0.8rem;
    color: #b0c4de;
    display: inline-flex;
    align-items: center;
    gap: 6px;
}

.metric-pill.good   { border-color: #2e7d52; color: #4caf8a; }
.metric-pill.warn   { border-color: #b07a20; color: #e0a030; }
.metric-pill.bad    { border-color: #8b2020; color: #e05555; }

/* ── Decision card ── */
.decision-card {
    background: #112240;
    border: 1px solid #1e3a5f;
    border-radius: 12px;
    padding: 28px 32px;
    margin-bottom: 20px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}

.decision-label {
    font-size: 0.75rem;
    font-weight: 600;
    color: #c9a84c;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-bottom: 6px;
}

.decision-title {
    font-size: 1.5rem;
    font-weight: 700;
    color: #e8eaf0;
    margin-bottom: 16px;
}

.situation-text {
    font-size: 0.95rem;
    line-height: 1.7;
    color: #b0c4de;
}

/* ── Choice buttons ── */
.stButton > button {
    background: #0a1e38 !important;
    color: #c8d8ea !important;
    border: 1px solid #2a4a6e !important;
    border-radius: 8px !important;
    padding: 12px 20px !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    width: 100% !important;
    text-align: left !important;
    transition: all 0.2s ease !important;
    line-height: 1.5 !important;
    white-space: normal !important;
    height: auto !important;
    min-height: 60px !important;
}

.stButton > button:hover {
    background: #112e50 !important;
    border-color: #c9a84c !important;
    color: #ffffff !important;
    transform: translateX(3px) !important;
}

/* ── Career tip callout ── */
.career-tip {
    background: #0d1f38;
    border-left: 4px solid #c9a84c;
    border-radius: 0 8px 8px 0;
    padding: 16px 20px;
    margin-top: 20px;
    font-size: 0.88rem;
    line-height: 1.6;
    color: #d4c18a;
}

.career-tip-label {
    font-weight: 700;
    color: #c9a84c;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 6px;
}

/* ── Consequence / explainer box ── */
.consequence-box {
    background: #0a1e35;
    border: 1px solid #1e3a5f;
    border-radius: 10px;
    padding: 22px 26px;
    margin-top: 18px;
    font-size: 0.92rem;
    line-height: 1.7;
    color: #c8d8ea;
}

.consequence-title {
    font-weight: 700;
    color: #80b4e0;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 10px;
}

/* ── Progress bar ── */
.progress-container {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
}

.progress-step {
    width: 32px;
    height: 6px;
    border-radius: 3px;
    background: #1e3050;
}

.progress-step.done     { background: #c9a84c; }
.progress-step.current  { background: #80b4e0; }

/* ── Tooltip styled terms ── */
.tooltip-term {
    font-weight: 700;
    color: #80b4e0;
    border-bottom: 1px dashed #80b4e0;
    cursor: help;
    text-decoration: none;
}

/* ── Performance review card ── */
.review-card {
    background: linear-gradient(135deg, #0f2140 0%, #112240 100%);
    border: 2px solid #c9a84c;
    border-radius: 16px;
    padding: 36px 40px;
    margin-bottom: 24px;
}

.review-name {
    font-size: 1.6rem;
    font-weight: 700;
    color: #c9a84c;
    margin-bottom: 4px;
}

.review-meta {
    font-size: 0.85rem;
    color: #8fa3bf;
    margin-bottom: 24px;
}

.score-bar {
    margin-bottom: 16px;
}

.score-label {
    font-size: 0.85rem;
    color: #b0c4de;
    margin-bottom: 4px;
    display: flex;
    justify-content: space-between;
}

.score-track {
    background: #0a1628;
    border-radius: 4px;
    height: 10px;
    overflow: hidden;
}

.score-fill {
    height: 100%;
    background: linear-gradient(90deg, #c9a84c, #e8c870);
    border-radius: 4px;
    transition: width 0.6s ease;
}

/* ── Intro page ── */
.intro-hero {
    background: linear-gradient(135deg, #0a1628 0%, #112240 60%, #0d2040 100%);
    border: 1px solid #c9a84c;
    border-radius: 16px;
    padding: 48px 52px;
    text-align: center;
    margin-bottom: 32px;
}

.intro-hero h1 {
    font-size: 2.6rem;
    font-weight: 800;
    color: #c9a84c;
    margin-bottom: 12px;
    letter-spacing: -0.02em;
}

.intro-hero .tagline {
    font-size: 1.1rem;
    color: #8fa3bf;
    margin-bottom: 32px;
}

/* ── Glossary sidebar ── */
.glossary-term-active {
    background: #0d2040;
    border-left: 3px solid #c9a84c;
    padding: 4px 8px;
    border-radius: 0 4px 4px 0;
    font-weight: 600;
    color: #c9a84c;
}

/* ── Metric change indicator ── */
.delta-good { color: #4caf8a; font-weight: 600; }
.delta-bad  { color: #e05555; font-weight: 600; }
.delta-neutral { color: #e0a030; font-weight: 600; }

/* ── General typography ── */
h1, h2, h3 { color: #e8eaf0; }
.stMarkdown p { color: #b0c4de; line-height: 1.7; }

/* ── Expander styling ── */
.streamlit-expanderHeader {
    background: #0d1f38 !important;
    color: #c9a84c !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
}

/* ── Input box ── */
.stTextInput > div > div > input {
    background: #0a1e38 !important;
    border: 1px solid #2a4a6e !important;
    color: #e8eaf0 !important;
    border-radius: 8px !important;
}

.stTextInput > div > div > input:focus {
    border-color: #c9a84c !important;
    box-shadow: 0 0 0 2px rgba(201,168,76,0.2) !important;
}

/* ── Divider ── */
hr {
    border-color: #1e3050;
    margin: 24px 0;
}
</style>
"""

# ─────────────────────────────────────────────────────────────
# GAME DATA — Decisions, choices, and fiscal deltas
# ─────────────────────────────────────────────────────────────

# Each decision has:
#   id, title, topic, terms (glossary terms highlighted this round)
#   choices: list of {label, short, description}
#   deltas: list of {fund_balance, gap_change, pension_ratio} — one per choice (index-matched)
#   scores: list of {fiscal, political, technical} contribution per choice

DECISIONS = [
    {
        "id": 1,
        "title": "Revenue Projection",
        "topic": "Setting the General Fund Forecast",
        "terms": ["CAFR", "fund balance", "structural deficit", "revenue estimation", "general fund"],
        "choices": [
            {
                "label": "A — Optimistic Forecast",
                "short": "Optimistic",
                "description": "Project revenues at 4.2% growth, reflecting the mayor's economic development narrative and recent permit activity.",
            },
            {
                "label": "B — Conservative Forecast",
                "short": "Conservative",
                "description": "Project revenues at 1.8% growth, erring on the side of caution given flat sales-tax trends and rising inflation.",
            },
            {
                "label": "C — Consensus Forecast",
                "short": "Consensus",
                "description": "Use the 2.9% average from three independent economic models, splitting the difference with documented methodology.",
            },
        ],
        "deltas": [
            {"fund_balance": +1.2, "gap_change": +800_000,  "pension_ratio": 0},   # optimistic — looks good short term
            {"fund_balance": -0.5, "gap_change": -400_000,  "pension_ratio": 0},   # conservative — slightly tightens budget
            {"fund_balance": +0.3, "gap_change": +200_000,  "pension_ratio": 0},   # consensus — balanced
        ],
        "scores": [
            {"fiscal": 1, "political": 3, "technical": 2},
            {"fiscal": 3, "political": 1, "technical": 3},
            {"fiscal": 3, "political": 2, "technical": 4},
        ],
    },
    {
        "id": 2,
        "title": "Departmental Requests",
        "topic": "Allocating a Constrained Budget",
        "terms": ["budget amendment", "service level", "hiring freeze", "discretionary spending", "departmental appropriation"],
        "choices": [
            {
                "label": "A — Recommend Targeted Cuts",
                "short": "Targeted Cuts",
                "description": "Identify $1.1M in low-priority line items across three departments. Requires detailed justification memos from each director.",
            },
            {
                "label": "B — Impose Citywide Hiring Freeze",
                "short": "Hiring Freeze",
                "description": "Freeze all non-sworn, non-essential positions. Saves ~$600K but may impact service delivery by Q3.",
            },
            {
                "label": "C — Reduce Service Levels",
                "short": "Service Reduction",
                "description": "Cut park maintenance frequency, library hours, and recreation programs. Saves $850K with visible community impact.",
            },
        ],
        "deltas": [
            {"fund_balance": +0.8, "gap_change": -1_100_000, "pension_ratio": 0},
            {"fund_balance": +0.4, "gap_change": -600_000,   "pension_ratio": 0},
            {"fund_balance": +0.5, "gap_change": -850_000,   "pension_ratio": 0},
        ],
        "scores": [
            {"fiscal": 4, "political": 2, "technical": 4},
            {"fiscal": 2, "political": 3, "technical": 2},
            {"fiscal": 3, "political": 1, "technical": 3},
        ],
    },
    {
        "id": 3,
        "title": "Pension / OPEB Funding",
        "topic": "Actuarially Required Contribution Decision",
        "terms": ["ARC", "GASB 68", "GASB 75", "OPEB", "pension liability", "unfunded liability", "actuarial"],
        "choices": [
            {
                "label": "A — Fully Fund the ARC",
                "short": "Full ARC",
                "description": "Appropriate the full $2.4M Actuarially Required Contribution. Strains the operating budget but improves the pension funding ratio.",
            },
            {
                "label": "B — Partially Fund (75%)",
                "short": "Partial ARC",
                "description": "Appropriate $1.8M (75% of ARC). Saves $600K short-term but increases unfunded liability and interest cost.",
            },
            {
                "label": "C — Defer to Next Year",
                "short": "Defer ARC",
                "description": "Make only minimum statutory payment ($900K). Releases $1.5M for operations now, but triggers a GASB 68 disclosure note.",
            },
        ],
        "deltas": [
            {"fund_balance": -1.5, "gap_change": -2_400_000, "pension_ratio": +4.0},
            {"fund_balance": -0.8, "gap_change": -1_800_000, "pension_ratio": +1.5},
            {"fund_balance": +0.5, "gap_change": -900_000,   "pension_ratio": -3.0},
        ],
        "scores": [
            {"fiscal": 5, "political": 1, "technical": 5},
            {"fiscal": 3, "political": 3, "technical": 3},
            {"fiscal": 1, "political": 4, "technical": 2},
        ],
    },
    {
        "id": 4,
        "title": "Mid-Year Amendment",
        "topic": "Sales Tax Shortfall — $256K Below Projection",
        "terms": ["budget amendment", "mid-year amendment", "variance", "encumbrance", "contingency reserve", "structural deficit"],
        "choices": [
            {
                "label": "A — Draw from Contingency Reserve",
                "short": "Use Reserve",
                "description": "Tap the $500K contingency line to cover the shortfall. Maintains department operations, but depletes the safety net.",
            },
            {
                "label": "B — Across-the-Board Spending Freeze",
                "short": "Spending Freeze",
                "description": "Issue a temporary freeze on non-essential expenditures across all departments for 60 days to absorb the variance.",
            },
            {
                "label": "C — Amend Budget and Cut One Department",
                "short": "Targeted Amendment",
                "description": "Formally amend the budget via council resolution, reducing one department's appropriation by the shortfall amount.",
            },
        ],
        "deltas": [
            {"fund_balance": -0.6, "gap_change": +256_000,  "pension_ratio": 0},
            {"fund_balance": -0.2, "gap_change": +150_000,  "pension_ratio": 0},
            {"fund_balance": -0.1, "gap_change": +100_000,  "pension_ratio": 0},
        ],
        "scores": [
            {"fiscal": 2, "political": 3, "technical": 2},
            {"fiscal": 3, "political": 2, "technical": 3},
            {"fiscal": 4, "political": 2, "technical": 5},
        ],
    },
    {
        "id": 5,
        "title": "Council Presentation",
        "topic": "Framing the Structural Deficit for Elected Officials",
        "terms": ["structural deficit", "transparency", "GFOA", "budget narrative", "fund balance policy"],
        "choices": [
            {
                "label": "A — Full Transparency",
                "short": "Full Transparency",
                "description": "Present the deficit clearly with multi-year projections, the pension trajectory, and three corrective scenarios — including tax increases.",
            },
            {
                "label": "B — Soften with Contingencies",
                "short": "Softened Framing",
                "description": "Present the gap but emphasize contingency plans and revenue upside scenarios, framing it as 'manageable with action.'",
            },
            {
                "label": "C — Defer the Hard Conversation",
                "short": "Defer",
                "description": "Present a balanced budget using one-time revenues and accounting flexibility. Delay structural discussion to next year's cycle.",
            },
        ],
        "deltas": [
            {"fund_balance": 0,    "gap_change": 0,           "pension_ratio": 0},
            {"fund_balance": 0,    "gap_change": +200_000,    "pension_ratio": 0},
            {"fund_balance": +0.5, "gap_change": +800_000,    "pension_ratio": 0},  # papering over makes future worse
        ],
        "scores": [
            {"fiscal": 4, "political": 2, "technical": 5},
            {"fiscal": 3, "political": 3, "technical": 3},
            {"fiscal": 1, "political": 4, "technical": 1},
        ],
    },
    {
        "id": 6,
        "title": "Year-End Close",
        "topic": "Allocating a $180K Surplus",
        "terms": ["fund balance", "rainy day fund", "one-time expenditure", "revenue assumption", "budget surplus", "GFOA"],
        "choices": [
            {
                "label": "A — Add to Rainy Day Fund",
                "short": "Rainy Day Fund",
                "description": "Designate the $180K surplus as a reserve contribution, building the Unassigned Fund Balance toward the GFOA-recommended 15% target.",
            },
            {
                "label": "B — One-Time Capital Expenditure",
                "short": "One-Time Spend",
                "description": "Use the surplus for a deferred maintenance project (roof repair on City Hall). Addresses infrastructure needs without recurring cost.",
            },
            {
                "label": "C — Reduce Next Year's Revenue Assumption",
                "short": "Revenue Reduction",
                "description": "Apply the surplus to reduce next year's required revenue projection, making next year's budget slightly easier to balance.",
            },
        ],
        "deltas": [
            {"fund_balance": +1.2, "gap_change": -180_000, "pension_ratio": 0},
            {"fund_balance": +0.2, "gap_change": -180_000, "pension_ratio": 0},
            {"fund_balance": +0.4, "gap_change": -100_000, "pension_ratio": 0},
        ],
        "scores": [
            {"fiscal": 5, "political": 2, "technical": 4},
            {"fiscal": 3, "political": 4, "technical": 3},
            {"fiscal": 3, "political": 3, "technical": 4},
        ],
    },
]

# ─────────────────────────────────────────────────────────────
# INITIAL FISCAL STATE
# ─────────────────────────────────────────────────────────────

INITIAL_FISCAL = {
    "fund_balance_pct": 8.2,       # % of general fund expenditures (GFOA recommends 15%+)
    "budget_gap": 3_200_000,       # structural deficit in dollars
    "pension_ratio": 62.4,         # pension funded ratio %
}

# Rating thresholds
def fund_balance_rating(pct):
    if pct >= 12: return "good"
    if pct >= 7:  return "warn"
    return "bad"

def gap_rating(gap):
    if gap <= 1_000_000: return "good"
    if gap <= 2_500_000: return "warn"
    return "bad"

def pension_rating(ratio):
    if ratio >= 75: return "good"
    if ratio >= 60: return "warn"
    return "bad"

# ─────────────────────────────────────────────────────────────
# GLOSSARY — 20 municipal finance terms
# ─────────────────────────────────────────────────────────────

GLOSSARY = [
    ("ARC", "Actuarially Required Contribution — the annual pension payment calculated by an actuary to keep the pension plan on track toward full funding."),
    ("actuarial", "A professional analysis of pension/OPEB liabilities using statistical modeling of mortality, retirement rates, and investment returns."),
    ("budget amendment", "A formal change to an adopted budget, typically requiring governing board approval, used to adjust appropriations mid-year."),
    ("budget narrative", "The written explanation accompanying a budget that contextualizes numbers for elected officials and the public."),
    ("CAFR", "Comprehensive Annual Financial Report — the audited financial statements of a government entity, now called the Annual Comprehensive Financial Report (ACFR)."),
    ("contingency reserve", "A budget line set aside for unforeseen expenses; drawing from it is a signal of fiscal stress."),
    ("departmental appropriation", "The legal spending authority granted to a department for a specific fiscal year."),
    ("discretionary spending", "Expenditures that are not legally mandated — parks, libraries, programs — that can be adjusted more easily."),
    ("encumbrance", "A commitment of funds (e.g., a purchase order) that hasn't yet been paid; encumbrances reduce available budget authority."),
    ("fund balance", "The government equivalent of equity — the difference between a fund's assets and liabilities. A key liquidity indicator."),
    ("fund balance policy", "A formal policy (GFOA recommends ≥15% of expenditures) defining minimum reserve levels for the general fund."),
    ("GASB 68", "Government Accounting Standards Board Statement 68 — requires governments to report their share of pension net liability on the balance sheet."),
    ("GASB 75", "GASB Statement 75 — same concept as GASB 68, but for Other Post-Employment Benefits (OPEB) like retiree health insurance."),
    ("general fund", "The primary operating fund of a government, typically supporting core services like police, fire, parks, and administration."),
    ("GFOA", "Government Finance Officers Association — the professional association setting best practice standards for public finance."),
    ("hiring freeze", "A temporary halt on filling vacant positions; a common short-term budget balancing tool that avoids layoffs."),
    ("OPEB", "Other Post-Employment Benefits — typically retiree health insurance. A major unfunded liability for many governments."),
    ("pension liability", "The present value of future pension payments owed to employees, less the current value of plan assets."),
    ("rainy day fund", "A reserve fund (often the Stabilization Fund) set aside for economic downturns or emergencies."),
    ("revenue estimation", "The process of forecasting tax and fee revenues for a budget year — a critical early step in the budget process."),
    ("service level", "The quantity or quality of a public service delivered (e.g., park mowing frequency, library hours)."),
    ("structural deficit", "A recurring budget gap that exists even in normal economic conditions — not caused by one-time events."),
    ("transparency", "In public finance, the full disclosure of fiscal conditions and assumptions to elected officials and citizens."),
    ("unfunded liability", "The gap between what a government owes in future pension/OPEB payments and what it has saved to pay them."),
    ("variance", "The difference between a budgeted amount and the actual amount; a negative revenue variance means revenues came in lower than expected."),
]

# ─────────────────────────────────────────────────────────────
# CLAUDE API — client and helper functions
# ─────────────────────────────────────────────────────────────

def get_claude_client():
    """Create Anthropic client using st.secrets or environment variable."""
    api_key = None
    try:
        api_key = st.secrets["ANTHROPIC_API_KEY"]
    except Exception:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        st.error("No Anthropic API key found. Set ANTHROPIC_API_KEY in secrets or environment.")
        st.stop()
    return anthropic.Anthropic(api_key=api_key)


SYSTEM_PROMPT = """You are Marcus Webb, a veteran municipal Finance Director with 22 years of experience
in government budgeting. You're mentoring a newly hired Budget Analyst at the City of Riverton through
their first full budget cycle. Riverton is a struggling mid-size American city of ~145,000 residents
facing a $3.2 million structural deficit, underfunded pension obligations at 62% funded status, and
flat revenue growth.

Your tone is professional but accessible — like a good manager debriefing a junior analyst after a
tough meeting. You explain real municipal finance concepts clearly, without condescension. You reference
real frameworks: GASB standards, GFOA best practices, CAFR/ACFR requirements. You occasionally
reference your own career experience to contextualize advice. Keep responses concise and actionable."""


def claude_call(prompt: str, spinner_msg: str = "Generating narrative...") -> str:
    """Make a Claude API call with error handling and spinner."""
    client = get_claude_client()
    try:
        with st.spinner(spinner_msg):
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
            )
        return response.content[0].text
    except anthropic.APIConnectionError:
        return "_[Network error — could not reach the Claude API. Please check your connection and refresh.]_"
    except anthropic.AuthenticationError:
        return "_[Authentication error — please verify your API key is valid.]_"
    except anthropic.RateLimitError:
        return "_[Rate limit reached — please wait a moment and try again.]_"
    except Exception as e:
        return f"_[Unexpected error generating narrative: {str(e)[:120]}]_"


# ─────────────────────────────────────────────────────────────
# SESSION STATE — initialization
# ─────────────────────────────────────────────────────────────

def init_state():
    """Initialize all session state variables on first run."""
    defaults = {
        "screen": "intro",            # intro | decision | review
        "player_name": "",
        "current_decision": 0,        # index into DECISIONS list (0-5)
        "choices_made": [],           # list of choice indices (0,1,2)
        "fiscal": dict(INITIAL_FISCAL),
        # Narrative cache — generated once per trigger, stored in state
        "opening_narrative": None,
        "decision_narratives": {},    # {decision_id: situation_text}
        "consequence_narratives": {}, # {decision_id: {choice_idx, consequence, explainer, tip}}
        "review_narrative": None,
        "scores": {"fiscal": 0, "political": 0, "technical": 0},
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


# ─────────────────────────────────────────────────────────────
# FISCAL STATE HELPERS
# ─────────────────────────────────────────────────────────────

def apply_delta(decision_idx: int, choice_idx: int):
    """Apply fiscal deltas for the given decision/choice combination."""
    delta = DECISIONS[decision_idx]["deltas"][choice_idx]
    st.session_state.fiscal["fund_balance_pct"] += delta["fund_balance"]
    st.session_state.fiscal["budget_gap"]       += delta["gap_change"]
    st.session_state.fiscal["pension_ratio"]    += delta["pension_ratio"]
    # Clamp values to realistic ranges
    st.session_state.fiscal["fund_balance_pct"] = max(0.0, min(25.0, st.session_state.fiscal["fund_balance_pct"]))
    st.session_state.fiscal["budget_gap"]       = max(0, st.session_state.fiscal["budget_gap"])
    st.session_state.fiscal["pension_ratio"]    = max(20.0, min(100.0, st.session_state.fiscal["pension_ratio"]))


def accumulate_scores(decision_idx: int, choice_idx: int):
    """Add this decision's scores to running totals."""
    s = DECISIONS[decision_idx]["scores"][choice_idx]
    for dim in ("fiscal", "political", "technical"):
        st.session_state.scores[dim] += s[dim]


def final_scores() -> dict:
    """Normalize accumulated scores to 1-5 scale."""
    n = len(DECISIONS)
    raw = st.session_state.scores
    return {
        "fiscal":    round(raw["fiscal"]    / (n * 1.0), 1),
        "political": round(raw["political"] / (n * 1.0), 1),
        "technical": round(raw["technical"] / (n * 1.0), 1),
    }


# ─────────────────────────────────────────────────────────────
# UI COMPONENTS — reusable building blocks
# ─────────────────────────────────────────────────────────────

def render_header():
    """Top header bar with city name, fiscal year, and health metrics."""
    f = st.session_state.fiscal
    fb   = f["fund_balance_pct"]
    gap  = f["budget_gap"]
    pr   = f["pension_ratio"]

    fb_cls = fund_balance_rating(fb)
    gp_cls = gap_rating(gap)
    pn_cls = pension_rating(pr)

    gap_str = f"${gap:,.0f}"

    st.markdown(f"""
    <div class="header-bar">
        <div>
            <div class="header-title">🏛️ City of Riverton — Balance the Books</div>
            <div class="header-subtitle">Fiscal Year 2024–25 &nbsp;·&nbsp; Budget Analyst Simulation</div>
        </div>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
            <div class="metric-pill {fb_cls}">📊 Fund Balance: {fb:.1f}%</div>
            <div class="metric-pill {gp_cls}">💰 Budget Gap: {gap_str}</div>
            <div class="metric-pill {pn_cls}">🏦 Pension Ratio: {pr:.1f}%</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_progress(current_idx: int):
    """Visual step progress indicator (1-indexed display)."""
    steps_html = ""
    for i in range(len(DECISIONS)):
        if i < current_idx:
            cls = "done"
        elif i == current_idx:
            cls = "current"
        else:
            cls = ""
        steps_html += f'<div class="progress-step {cls}"></div>'

    st.markdown(f"""
    <div style="margin-bottom:8px;">
        <span style="font-size:0.75rem;color:#8fa3bf;text-transform:uppercase;letter-spacing:0.1em;">
            Decision {current_idx + 1} of {len(DECISIONS)}
        </span>
    </div>
    <div class="progress-container">{steps_html}</div>
    """, unsafe_allow_html=True)


def render_glossary(active_terms: list = None):
    """Sidebar glossary with active terms highlighted."""
    active_terms = active_terms or []
    st.sidebar.markdown("## 📖 Budget Glossary")
    st.sidebar.markdown(
        "<span style='font-size:0.8rem;color:#8fa3bf;'>Terms relevant to the current decision are highlighted.</span>",
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("---")

    for term, definition in sorted(GLOSSARY, key=lambda x: x[0]):
        is_active = any(term.lower() in at.lower() or at.lower() in term.lower() for at in active_terms)
        with st.sidebar.expander(f"{'🟡 ' if is_active else ''}{term}", expanded=False):
            st.markdown(f"<span style='font-size:0.88rem;color:#b0c4de;'>{definition}</span>", unsafe_allow_html=True)


def tooltip_html(term: str, definition: str) -> str:
    """Return HTML for an inline tooltip term."""
    safe_def = definition.replace('"', '&quot;').replace("'", "&#39;")
    return f'<span class="tooltip-term" title="{safe_def}">{term}</span>'


# ─────────────────────────────────────────────────────────────
# SCREENS
# ─────────────────────────────────────────────────────────────

def screen_intro():
    """Introduction / character setup screen."""
    render_glossary()

    st.markdown("""
    <div class="intro-hero">
        <h1>Balance the Books</h1>
        <div class="tagline">A Municipal Budget Analyst Career Simulation</div>
        <div style="font-size:0.9rem;color:#6a8aaa;max-width:600px;margin:0 auto;">
            Step into the role of a newly hired Budget Analyst for the City of Riverton.<br>
            Navigate a full fiscal year of hard choices, tight budgets, and real consequences.
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("""
        <div class="decision-card">
            <div class="decision-label">Your Mission</div>
            <div class="decision-title" style="font-size:1.1rem;">Riverton Is In Trouble</div>
            <div class="situation-text">
                The City of Riverton faces a <strong>$3.2 million structural deficit</strong>,
                pension obligations funded at only <strong>62.4%</strong>, and a general fund
                balance hovering near the danger zone at <strong>8.2%</strong>.<br><br>
                You've just been hired as Budget Analyst. The Finance Director has given you
                six critical decisions to navigate over the next fiscal year. Your choices
                will shape the city's fiscal health — and your career trajectory.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="decision-card" style="margin-top:0;">
            <div class="decision-label">What You'll Learn</div>
            <div class="situation-text">
                ✦ Revenue forecasting & fund accounting<br>
                ✦ Pension funding (GASB 68/75, ARC)<br>
                ✦ Mid-year budget amendments<br>
                ✦ Presenting hard truths to elected officials<br>
                ✦ Year-end surplus strategies<br>
                ✦ GFOA best practices throughout
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="decision-card">
            <div class="decision-label">Get Started</div>
            <div class="decision-title" style="font-size:1.1rem;">Enter Your Name</div>
        """, unsafe_allow_html=True)

        player_name = st.text_input(
            "Your name (for the performance review)",
            placeholder="e.g., Jordan Rivera",
            key="name_input",
            label_visibility="collapsed",
        )

        if player_name.strip():
            if st.button("🏛️  Begin Your First Budget Cycle", use_container_width=True):
                st.session_state.player_name = player_name.strip()
                # Generate opening narrative
                prompt = f"""The player's name is {player_name}.
Write a 3-paragraph opening narrative introducing them to their first day as Budget Analyst
for the City of Riverton. Set the scene: it's early January, the budget process is underway,
Finance Director Marcus Webb (you) has called them into your office. Describe the city's fiscal
challenges in vivid but professional terms. End with a sentence that transitions them into
Decision 1: setting the revenue projection for the general fund.
Keep it immersive and under 250 words."""
                st.session_state.opening_narrative = claude_call(prompt, "Setting the scene in Riverton...")
                st.session_state.screen = "decision"
                st.rerun()
        else:
            st.markdown(
                "<div style='color:#5a7a9a;font-size:0.85rem;margin-top:8px;'>Enter your name above to begin.</div>",
                unsafe_allow_html=True,
            )

        st.markdown("</div>", unsafe_allow_html=True)

        # City snapshot card
        st.markdown("""
        <div class="decision-card" style="margin-top:16px;">
            <div class="decision-label">Riverton At a Glance</div>
            <div class="situation-text" style="font-size:0.85rem;">
                📍 Population: ~145,000<br>
                💼 Employees: 1,240 FTE<br>
                📅 Fiscal Year: July 1 – June 30<br>
                🏦 Pension Plan: Defined Benefit (closed to new hires)<br>
                📉 Bond Rating: AA– (under review for downgrade)<br>
                🗳️ Council: 7-member, mixed fiscal views<br>
                💵 General Fund Budget: ~$68M
            </div>
        </div>
        """, unsafe_allow_html=True)


def screen_decision():
    """Main decision-making screen for decisions 1-6."""
    render_header()

    idx = st.session_state.current_decision
    decision = DECISIONS[idx]

    # Sidebar glossary with current decision's terms highlighted
    render_glossary(active_terms=decision["terms"])

    # Show opening narrative on first decision
    if idx == 0 and st.session_state.opening_narrative:
        with st.expander("📋 Director Webb's Briefing — Start Here", expanded=True):
            st.markdown(
                f"<div class='situation-text'>{st.session_state.opening_narrative}</div>",
                unsafe_allow_html=True,
            )

    # Progress indicator
    render_progress(idx)

    # Generate situation narrative if not cached
    if decision["id"] not in st.session_state.decision_narratives:
        choices_summary = "\n".join(
            f"- Option {chr(65+i)}: {c['short']}" for i, c in enumerate(decision["choices"])
        )
        prompt = f"""Write a situation briefing for Decision {decision['id']}: "{decision['title']}".
Topic: {decision["topic"]}
Player choices available:
{choices_summary}

Current city fiscal status:
- Fund balance: {st.session_state.fiscal['fund_balance_pct']:.1f}% (GFOA recommends 15%+)
- Budget gap: ${st.session_state.fiscal['budget_gap']:,.0f}
- Pension funded ratio: {st.session_state.fiscal['pension_ratio']:.1f}%

Write 2 paragraphs (under 180 words total) of narrative context for this decision moment.
Make it feel like a real internal memo or office briefing. Mention one specific detail that
makes it feel concrete and real (a department name, a council member's concern, a deadline).
Do NOT describe or recommend the choices — just set up the situation."""
        st.session_state.decision_narratives[decision["id"]] = claude_call(
            prompt, f"Preparing Decision {decision['id']} briefing..."
        )

    # Decision card
    st.markdown(f"""
    <div class="decision-card">
        <div class="decision-label">Decision {decision['id']} of {len(DECISIONS)}</div>
        <div class="decision-title">{decision['title']}</div>
        <div style="color:#8fa3bf;font-size:0.82rem;margin-bottom:14px;">{decision['topic']}</div>
        <div class="situation-text">
            {st.session_state.decision_narratives[decision['id']]}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Check if this decision already has a consequence (player already chose)
    already_chosen = decision["id"] in st.session_state.consequence_narratives

    if not already_chosen:
        # Show choices
        st.markdown("### Your Recommendation")
        st.markdown(
            "<div style='color:#8fa3bf;font-size:0.85rem;margin-bottom:16px;'>Select the approach you recommend to Finance Director Webb:</div>",
            unsafe_allow_html=True,
        )

        for i, choice in enumerate(decision["choices"]):
            col_btn, col_desc = st.columns([1, 2], gap="medium")
            with col_btn:
                if st.button(choice["label"], key=f"choice_{idx}_{i}", use_container_width=True):
                    _process_choice(idx, i)
            with col_desc:
                st.markdown(
                    f"<div style='color:#8fa3bf;font-size:0.87rem;padding:10px 0;line-height:1.6;'>{choice['description']}</div>",
                    unsafe_allow_html=True,
                )

    else:
        # Show consequence + next button
        cached = st.session_state.consequence_narratives[decision["id"]]
        chosen_idx = cached["choice_idx"]
        chosen = decision["choices"][chosen_idx]

        st.markdown(f"""
        <div style="margin-bottom:16px;">
            <span style="color:#4caf8a;font-weight:600;">✓ You chose:</span>
            <span style="color:#e8eaf0;margin-left:8px;">{chosen['label']} — {chosen['short']}</span>
        </div>
        """, unsafe_allow_html=True)

        # Consequence narrative
        st.markdown(f"""
        <div class="consequence-box">
            <div class="consequence-title">📊 Fiscal Consequence</div>
            {cached['consequence']}
        </div>
        """, unsafe_allow_html=True)

        # Explainer
        st.markdown(f"""
        <div class="consequence-box" style="margin-top:12px;border-color:#1e4070;">
            <div class="consequence-title">🎓 What This Means in Practice</div>
            {cached['explainer']}
        </div>
        """, unsafe_allow_html=True)

        # Career Tip callout
        st.markdown(f"""
        <div class="career-tip">
            <div class="career-tip-label">💼 Career Tip</div>
            {cached['tip']}
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Next decision or performance review
        if idx < len(DECISIONS) - 1:
            if st.button(f"Continue to Decision {idx + 2} →", use_container_width=False):
                st.session_state.current_decision += 1
                st.rerun()
        else:
            if st.button("📋 View Your Performance Review →", use_container_width=False):
                st.session_state.screen = "review"
                st.rerun()


def _process_choice(decision_idx: int, choice_idx: int):
    """Handle a player's choice: apply deltas, accumulate scores, generate narratives."""
    decision = DECISIONS[decision_idx]
    choice   = decision["choices"][choice_idx]

    # Update fiscal state
    apply_delta(decision_idx, choice_idx)
    accumulate_scores(decision_idx, choice_idx)

    # Build all 3 choices description for context
    all_choices_text = "\n".join(
        f"  - {c['label']}: {c['description']}" for c in decision["choices"]
    )

    # Generate consequence + explainer + career tip in one call
    prompt = f"""Decision {decision['id']}: "{decision['title']}" — {decision['topic']}

The Budget Analyst chose: {choice['label']} — "{choice['description']}"

Other options they could have chosen:
{all_choices_text}

Current fiscal status after decision:
- Fund balance: {st.session_state.fiscal['fund_balance_pct']:.1f}%
- Budget gap: ${st.session_state.fiscal['budget_gap']:,.0f}
- Pension funded ratio: {st.session_state.fiscal['pension_ratio']:.1f}%

Please write THREE clearly separated sections:

CONSEQUENCE: (2-3 sentences) What immediately happens as a result of this choice in Riverton. Be specific and vivid — mention real-world ripple effects. Start with "As a result of this decision..."

EXPLAINER: (2-3 sentences) What a real budget analyst should understand about this type of decision in municipal finance practice. Reference specific concepts like GASB standards, GFOA best practices, or fund accounting rules where relevant.

CAREER TIP: (2 sentences) A practical career tip for someone preparing for budget analyst interviews or their first government finance role. Connect directly to this decision type. Format as: "In [context], expect [specific situation]..."

Use exactly these headers: CONSEQUENCE:, EXPLAINER:, CAREER TIP:"""

    raw = claude_call(prompt, "Analyzing your decision...")

    # Parse sections
    consequence = _extract_section(raw, "CONSEQUENCE", "EXPLAINER")
    explainer   = _extract_section(raw, "EXPLAINER", "CAREER TIP")
    tip         = _extract_section(raw, "CAREER TIP", None)

    st.session_state.consequence_narratives[decision["id"]] = {
        "choice_idx":  choice_idx,
        "consequence": consequence,
        "explainer":   explainer,
        "tip":         tip,
    }

    st.rerun()


def _extract_section(text: str, start_header: str, end_header: str | None) -> str:
    """Extract a section from Claude's structured output."""
    try:
        start = text.index(f"{start_header}:") + len(start_header) + 1
        if end_header:
            end = text.index(f"{end_header}:")
            return text[start:end].strip()
        return text[start:].strip()
    except ValueError:
        # Fallback: return the whole text if parsing fails
        return text.strip()


def screen_review():
    """Year-end performance review screen."""
    render_glossary()

    scores = final_scores()
    name   = st.session_state.player_name or "Budget Analyst"

    st.markdown("<br>", unsafe_allow_html=True)

    # Generate review narrative if not cached
    if not st.session_state.review_narrative:
        # Summarize all 6 decisions
        decisions_summary = []
        for i, dec in enumerate(DECISIONS):
            cached = st.session_state.consequence_narratives.get(dec["id"])
            if cached:
                chosen = dec["choices"][cached["choice_idx"]]
                decisions_summary.append(f"Decision {i+1} ({dec['title']}): chose '{chosen['short']}'")

        decisions_text = "\n".join(decisions_summary)
        s = scores

        job_titles = [
            "Budget Analyst I/II (Entry to Mid-Level)",
            "Financial Analyst — Government Sector",
            "Management Analyst — City/County Government",
            "Senior Budget Analyst / Budget Officer",
            "Finance Director (long-term career path)",
        ]

        prompt = f"""Write a formal but warm Year-End Performance Review for {name},
who just completed their first budget cycle as Budget Analyst for the City of Riverton.

Their decisions throughout the year:
{decisions_text}

Their performance scores (on a 1-5 scale):
- Fiscal Prudence: {s['fiscal']:.1f}/5
- Political Judgment: {s['political']:.1f}/5
- Technical Knowledge: {s['technical']:.1f}/5

Final city fiscal status:
- Fund balance: {st.session_state.fiscal['fund_balance_pct']:.1f}% (started at 8.2%)
- Budget gap: ${st.session_state.fiscal['budget_gap']:,.0f} (started at $3,200,000)
- Pension funded ratio: {st.session_state.fiscal['pension_ratio']:.1f}% (started at 62.4%)

Write a 4-paragraph performance review as Finance Director Marcus Webb:
1. Overall assessment of their first year performance
2. Specific strengths demonstrated (reference their actual decisions)
3. Areas for development and growth
4. Career trajectory and what they're prepared for

Tone: formal, honest, supportive — like a real government performance review from a good manager.
Keep it under 350 words."""

        st.session_state.review_narrative = claude_call(prompt, "Writing your performance review...")

    # ── Review card ──
    st.markdown(f"""
    <div class="review-card">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:16px;">
            <div>
                <div class="review-name">{name}</div>
                <div class="review-meta">Budget Analyst, City of Riverton &nbsp;·&nbsp; Annual Performance Review &nbsp;·&nbsp; FY 2024–25</div>
                <div class="review-meta">Reviewing Manager: Marcus Webb, Finance Director</div>
            </div>
            <div style="text-align:right;">
                <div style="font-size:0.75rem;color:#8fa3bf;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:6px;">Overall Rating</div>
                <div style="font-size:2rem;font-weight:800;color:#c9a84c;">
                    {_overall_rating(scores)}
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Score bars ──
    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("### Performance Dimensions")
        _render_score_bar("Fiscal Prudence", scores["fiscal"],
                          "Sound financial management and long-term thinking")
        _render_score_bar("Political Judgment", scores["political"],
                          "Balancing stakeholder needs and political realities")
        _render_score_bar("Technical Knowledge", scores["technical"],
                          "GASB standards, GFOA practices, fund accounting")

        # City outcomes
        st.markdown("### City Outcomes After Your Year")
        fb = st.session_state.fiscal["fund_balance_pct"]
        gap = st.session_state.fiscal["budget_gap"]
        pr = st.session_state.fiscal["pension_ratio"]

        fb_delta  = fb - INITIAL_FISCAL["fund_balance_pct"]
        gap_delta = gap - INITIAL_FISCAL["budget_gap"]
        pr_delta  = pr - INITIAL_FISCAL["pension_ratio"]

        def fmt_delta(val, invert=False):
            positive = val >= 0
            if invert:
                positive = not positive
            color = "delta-good" if positive else "delta-bad"
            sign = "+" if val >= 0 else ""
            return f'<span class="{color}">{sign}{val:.1f}</span>'

        def fmt_dollar_delta(val):
            color = "delta-good" if val <= 0 else "delta-bad"
            sign = "+" if val >= 0 else ""
            return f'<span class="{color}">{sign}${val:,.0f}</span>'

        st.markdown(f"""
        <div class="consequence-box">
            <table style="width:100%;border-collapse:collapse;font-size:0.88rem;">
                <tr style="border-bottom:1px solid #1e3050;">
                    <td style="padding:8px 0;color:#8fa3bf;">Metric</td>
                    <td style="padding:8px 0;color:#8fa3bf;">Start</td>
                    <td style="padding:8px 0;color:#8fa3bf;">End</td>
                    <td style="padding:8px 0;color:#8fa3bf;">Change</td>
                </tr>
                <tr style="border-bottom:1px solid #0d1f38;">
                    <td style="padding:8px 0;color:#b0c4de;">Fund Balance %</td>
                    <td style="padding:8px 0;color:#e8eaf0;">8.2%</td>
                    <td style="padding:8px 0;color:#e8eaf0;">{fb:.1f}%</td>
                    <td style="padding:8px 0;">{fmt_delta(fb_delta)}%</td>
                </tr>
                <tr style="border-bottom:1px solid #0d1f38;">
                    <td style="padding:8px 0;color:#b0c4de;">Budget Gap</td>
                    <td style="padding:8px 0;color:#e8eaf0;">$3,200,000</td>
                    <td style="padding:8px 0;color:#e8eaf0;">${gap:,.0f}</td>
                    <td style="padding:8px 0;">{fmt_dollar_delta(gap_delta)}</td>
                </tr>
                <tr>
                    <td style="padding:8px 0;color:#b0c4de;">Pension Ratio</td>
                    <td style="padding:8px 0;color:#e8eaf0;">62.4%</td>
                    <td style="padding:8px 0;color:#e8eaf0;">{pr:.1f}%</td>
                    <td style="padding:8px 0;">{fmt_delta(pr_delta)}%</td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("### Director Webb's Review")
        st.markdown(
            f"<div class='situation-text'>{st.session_state.review_narrative}</div>",
            unsafe_allow_html=True,
        )

    # ── What This Prepares You For ──
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### What This Simulation Prepares You For")

    roles_col, skills_col = st.columns([1, 1], gap="large")
    with roles_col:
        st.markdown("""
        <div class="decision-card">
            <div class="decision-label">Real Job Titles</div>
            <div class="situation-text" style="font-size:0.88rem;">
                📋 <strong>Budget Analyst I / II</strong> — City, County, or State government<br><br>
                📊 <strong>Financial Analyst</strong> — Government & Nonprofit Sector<br><br>
                📁 <strong>Management Analyst</strong> — Local Government Operations<br><br>
                🏛️ <strong>Senior Budget Analyst / Budget Officer</strong><br><br>
                🎓 <strong>Government Finance Fellow</strong> — GFOA Fellowship Program<br><br>
                📈 <strong>Finance Director</strong> — Long-term career trajectory
            </div>
        </div>
        """, unsafe_allow_html=True)

    with skills_col:
        st.markdown("""
        <div class="decision-card">
            <div class="decision-label">Skills Demonstrated</div>
            <div class="situation-text" style="font-size:0.88rem;">
                ✦ <strong>Fund accounting</strong> — General Fund, fund balance policy<br><br>
                ✦ <strong>Revenue forecasting</strong> — economic assumptions, sensitivity<br><br>
                ✦ <strong>Pension literacy</strong> — GASB 68/75, ARC, funded ratio<br><br>
                ✦ <strong>Budget amendment process</strong> — mid-year variance management<br><br>
                ✦ <strong>Stakeholder communication</strong> — council presentations<br><br>
                ✦ <strong>GFOA best practices</strong> — reserve policy, transparency standards
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Play Again ──
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔄  Play Again with Different Choices", use_container_width=False):
        # Clear all state and restart
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


def _render_score_bar(label: str, score: float, description: str):
    """Render a single labeled score bar."""
    pct = (score / 5.0) * 100
    color = "#c9a84c" if score >= 3.5 else ("#80b4e0" if score >= 2.5 else "#e05555")
    st.markdown(f"""
    <div class="score-bar">
        <div class="score-label">
            <span style="color:#b0c4de;">{label}</span>
            <span style="color:#c9a84c;font-weight:700;">{score:.1f} / 5.0</span>
        </div>
        <div style="font-size:0.75rem;color:#5a7a9a;margin-bottom:6px;">{description}</div>
        <div class="score-track">
            <div class="score-fill" style="width:{pct:.0f}%;background:linear-gradient(90deg,{color},{color}cc);"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def _overall_rating(scores: dict) -> str:
    """Return an overall letter rating based on scores."""
    avg = (scores["fiscal"] + scores["political"] + scores["technical"]) / 3.0
    if avg >= 4.2: return "Outstanding"
    if avg >= 3.5: return "Exceeds Expectations"
    if avg >= 2.5: return "Meets Expectations"
    if avg >= 1.8: return "Needs Improvement"
    return "Unsatisfactory"


# ─────────────────────────────────────────────────────────────
# MAIN — App entry point
# ─────────────────────────────────────────────────────────────

def main():
    # Inject CSS
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    # Initialize session state
    init_state()

    # Route to correct screen
    screen = st.session_state.screen

    if screen == "intro":
        screen_intro()
    elif screen == "decision":
        screen_decision()
    elif screen == "review":
        screen_review()
    else:
        st.error(f"Unknown screen: {screen}")


if __name__ == "__main__":
    main()
