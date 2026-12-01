"""Axis 4, the organisation: how do employers equip, govern and pay for AI, and who controls what it sees?

- AIUse: how AI is used in the organisation (from "not used" to "measured in performance reviews").
- AITry: which tools (one approved tool, a few, every team its own...).
- AIToken: what the organisation did about AI usage and spending. AIAdopt: what matters to adopt a tool.
- TechBudget: did the department budget go up or down.
- KnowAgentTrust: who controls the information the AI uses. AIRetain: who should control AI memory
  (AI users only).
AIUse and KnowAgentTrust were seen by AI users and non-users, so we can link them to ContextFreq.
"""
from __future__ import annotations

from analysis.compare import Measure
from analysis.people import LATE

AIUSE_ORDER = [
    "My organization does not currently use AI tools or agents for work",
    "AI use is mostly optional and left up to individuals",
    "Some teams actively encourage AI use, but practices vary across the organization",
    "My organization provides approved AI tools and guidance for how to use them",
    "My organization expects some employees to use AI tools for certain types of work",
    "My organization measures or evaluates AI use as part of employee or team performance",
]
AIUSE_SHORT = {
    AIUSE_ORDER[0]: "Not used at work",
    AIUSE_ORDER[1]: "Optional, left to each person",
    AIUSE_ORDER[2]: "Some teams encourage it",
    AIUSE_ORDER[3]: "Approved tools and guidance",
    AIUSE_ORDER[4]: "Expected for some work",
    AIUSE_ORDER[5]: "Measured in performance reviews",
}

CONTROL_ORDER = [
    "I decide exactly what information to give the AI tool",
    "I choose from available sources, files, or systems",
    "The AI tool chooses the information automatically",
    "Someone else manages what information the AI tool can access",
    "I am not sure what information the AI tool uses",
    "I do not use AI tools or agents for work",
]
CONTROL_SHORT = {
    CONTROL_ORDER[0]: "I decide exactly what the AI gets",
    CONTROL_ORDER[1]: "I choose from available sources",
    CONTROL_ORDER[2]: "The AI chooses by itself",
    CONTROL_ORDER[3]: "Someone else manages it",
    CONTROL_ORDER[4]: "I am not sure what it uses",
    CONTROL_ORDER[5]: "I do not use AI tools at work",
}
NOT_USING = (CONTROL_ORDER[5],)

RETAIN_ORDER = ["Just me", "My team", "My organization centrally", "I do not want AI to retain memory", "Not sure"]
BUDGET_ORDER = ["Increased", "Stayed the same", "Decreased", "I don't know"]

CONTEXT_LATE = Measure("Find context too late", "ContextFreq", tuple(LATE))

MEASURES = [
    Measure("Approved tools and guidance", "AIUse", (AIUSE_ORDER[3],), exclude=("Not sure",)),
    Measure("AI use measured in performance", "AIUse", (AIUSE_ORDER[5],), exclude=("Not sure",)),
    Measure("AI not used at work", "AIUse", (AIUSE_ORDER[0],), exclude=("Not sure",)),
    Measure("Set limits on AI usage or spending", "AIToken",
            ("Set limits on AI tool or model usage or spending",), exclude=("Not sure",)),
    Measure("Department budget went up", "TechBudget", ("Increased",), exclude=("I don't know",)),
    Measure("Decide exactly what the AI sees", "KnowAgentTrust", (CONTROL_ORDER[0],), exclude=NOT_USING),
    Measure("Not sure what the AI uses", "KnowAgentTrust", (CONTROL_ORDER[4],), exclude=NOT_USING),
]
