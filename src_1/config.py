"""Everything that may change in one place: thresholds, columns, dashboard numbers. No Streamlit here.

The decisions behind these values are listed in docs/decisions.md.
"""
from __future__ import annotations

from dataclasses import dataclass

YEAR = 2026
MIN_N = 50  # a share based on fewer respondents is hidden

# Exact answer of AISelect for people who don't use AI (with the curly apostrophe of the survey).
NO_AI_ANSWER = "I don’t use AI tools"

# ---- numeric clean-up (docs/decisions.md, decisions 7 and 8) ----------------------------
# "clip": values above the limit are set to the limit.
# "drop": values above the limit are treated as missing, because they can't be real.
NUMERIC_RULES = {
    "YearsCode": ("clip", 60),
    "WorkExp": ("clip", 60),
    "ToolCount": ("drop", 200),
    "AIToolCount": ("drop", 50),
    "KnowledgeA": ("drop", 168),  # more hours than in a week
}

# ---- experience groups (built from YearsCode) -------------------------------------------
EXPERIENCE_COLUMN = "YearsCode"
EXPERIENCE_BINS = [-1, 4, 9, 19, 60]
EXPERIENCE_LABELS = ["0-4 years", "5-9 years", "10-19 years", "20+ years"]

ORG_SIZE_ORDER = [
    "Just me - I am a freelancer, sole proprietor, etc.",
    "Less than 20 employees",
    "20 to 99 employees",
    "100 to 499 employees",
    "500 to 999 employees",
    "1,000 to 4,999 employees",
    "5,000 to 9,999 employees",
    "10,000 or more employees",
    "I don’t know",
]

# ---- columns read from the csv ----------------------------------------------------------
# The app only reads the columns it needs (less memory, faster start).
# Each axis owner adds the columns of their axis to their own list.
COMMON_COLUMNS = [
    "ResponseId", "Country", "Role", "YearsCode", "WorkExp", "OrgSize", "Industry", "Employment",
    "AISelect", "KnowledgeA", "ContextFreq", "Answers", "SOChange", "AITrust",
    "AIToolCount", "ToolCount",
]
AXIS_COLUMNS: dict[str, list[str]] = {
    "1 The people": ["ContextProblems", "ICorPM", "ConvertedCompYearly"],
    "2 The sources": ["KnowledgeQ", "AnswersTrust"],
    "3 AI as a source": ["AIComplex", "Disruption", "AIWorkNext", "KnowledgeSourceAI"],
    "4 The organisation": ["AIUse", "AITry", "AIAdopt", "AIToken", "TechBudget", "KnowAgentTrust",
                           "AIRetain", "PurchasePower"],
    "5 The work itself": ["JobSat", "JobEase", "JobDifficulty", "JobSatComplacent", "AIDaily"],
}
# Matrix questions: every column starting with one of these is read.
COLUMN_PREFIXES = ("KnowledgeAcc_", "KnowledgeTime_", "KnowledgeSource_", "AIImpact_", "AISat_", "AIFreq_")


def wanted_columns() -> set[str]:
    cols = set(COMMON_COLUMNS)
    for axis_cols in AXIS_COLUMNS.values():
        cols.update(axis_cols)
    return cols


def is_wanted(column: str) -> bool:
    return column in wanted_columns() or column.startswith(COLUMN_PREFIXES)


# ---- main dashboard (docs/02_framing.md, section 5) -------------------------------------
MESSAGE = "AI did not fix the knowledge problem for developers. It moved it."
MESSAGE_DETAIL = "From finding answers to giving context and checking what the AI says."


@dataclass(frozen=True)
class Kpi:
    label: str
    column: str
    options: tuple[str, ...]  # a respondent counts if they chose at least one of these
    definition: str
    base_note: str = ""


KPIS = [
    Kpi("Ask an AI agent to find answers", "Answers", ("Ask an AI agent",),
        'Chose "Ask an AI agent" among the 3 things they turn to first to find answers.'),
    Kpi("Find important context too late", "ContextFreq", ("Often", "Very often"),
        'Answered "Often" or "Very often" to: how often do you discover important context '
        'only after you have started or completed a task? "Not sure" and "Not applicable" stay in '
        "the base, like in the official results."),
    Kpi("Trust AI only if they can check it", "AITrust", ("I trust it when I can easily verify the output",),
        'Answered "I trust it when I can easily verify the output".',
        base_note="asked almost only to AI users"),
    Kpi("Visit Stack Overflow less for simple questions", "SOChange", ("Visit less for simple questions",),
        'Chose "Visit less for simple questions" when asked how AI changed their Stack Overflow use.'),
]
