"""Axis 3, AI as a source: can AI be trusted as a source, and what do people check before using it?

- AITrust, AIComplex, AIWorkNext: almost only AI users answered them (docs/02_framing.md), so we compare
  heavy and light AI users (AI use intensity) and not users with non-users.
- Disruption (AI mistakes that cost the most time) and KnowledgeSourceAI (importance of source attribution)
  were seen by both groups.
"""
from __future__ import annotations

from analysis.compare import Measure

TRUST_ORDER = [
    "I do not trust it for most work tasks",
    "I trust it for low-risk work tasks only",
    "I trust it when I can easily verify the output",
    "I trust it for many tasks, but not important work decisions",
    "I trust it for many tasks, including important work decisions",
    "Not sure / I do not use AI tools",
]
VERIFY = "I trust it when I can easily verify the output"

COMPLEX_ORDER = [
    "Very poor at handling complex tasks",
    "Bad at handling complex tasks",
    "Neither good or bad at handling complex tasks",
    "Good, but not great at handling complex tasks",
    "Very well at handling complex tasks",
    "I don't use AI tools for complex tasks / I don't know",
]
COMPLEX_LABELS = {o: o.replace(" at handling complex tasks", "") for o in COMPLEX_ORDER}

ATTRIBUTION_ORDER = ["Very important", "Important", "Somewhat important", "Not very important", "Least important"]

# answers that mean "no opinion" or "doesn't apply": left out of the base of a measure
NO_AI = ("I do not use AI tools.",)

MEASURES = [
    Measure("Trust AI only if they can verify it", "AITrust", (VERIFY,),
            exclude=("Not sure / I do not use AI tools",)),
    Measure("Do not trust AI for most tasks", "AITrust", ("I do not trust it for most work tasks",),
            exclude=("Not sure / I do not use AI tools",)),
    Measure("Say AI handles complex tasks well", "AIComplex",
            ("Very well at handling complex tasks", "Good, but not great at handling complex tasks"),
            exclude=("I don't use AI tools for complex tasks / I don't know",)),
    Measure("Run the answer locally first", "AIWorkNext", ("Run it locally",), exclude=NO_AI),
    Measure("Use the answer as-is", "AIWorkNext", ("Use as-is",), exclude=NO_AI),
    Measure("Lost time because of missing context", "Disruption", ("Missing context",)),
    Measure("Source attribution is important", "KnowledgeSourceAI", ("Very important", "Important")),
]
