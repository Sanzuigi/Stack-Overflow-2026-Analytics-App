"""Axis 3, AI as a source: can AI be trusted as a source, and what do people check before using it?"""
import streamlit as st

from analysis.ai_source import (ATTRIBUTION_ORDER, COMPLEX_LABELS, COMPLEX_ORDER, MEASURES, NO_AI, TRUST_ORDER,
                                VERIFY)
from analysis.compare import GROUPINGS, heatmap, measures_by_group, scale_bars
from src.charts import bar_shares
from src.metrics import caption, option_shares
from ui.common import AXES, footer, get_data, page_header, sidebar_filters, who


def remembered_select(label: str, options: list[str], key: str) -> str:
    """Selectbox that keeps its value when the reader changes page (same idea as the sidebar filters)."""
    saved = st.session_state.get(key, options[0])
    choice = st.selectbox(label, options, index=options.index(saved) if saved in options else 0)
    st.session_state[key] = choice
    return choice


df = get_data()
f, data = sidebar_filters(df)
_, title, question = AXES[2]
page_header(f"Axis {title}", question)
st.markdown(
    "Most questions of this page were only shown to AI users, so the n is the number of AI users who answered. "
    "To compare people we use how much they use AI, not users against non-users."
)

# Main chart: how much people trust AI
trust = option_shares(data, "AITrust", order=TRUST_ORDER)
st.plotly_chart(scale_bars(
    trust, TRUST_ORDER, title="How much respondents trust the output of AI tools at work",
    caption_text=caption(who(f, "AITrust", "asked almost only to AI users"), trust.n),
    highlight=[VERIFY],
), width="stretch")

# What they do before using an answer
st.subheader("What people do before using an AI answer")
work_next = option_shares(data[~data["AIWorkNext"].isin(NO_AI)], "AIWorkNext", multi=True)
work_next.table = work_next.table[~work_next.table["option"].isin(NO_AI)]  # not an action, left out
st.plotly_chart(bar_shares(
    work_next, title="What respondents usually do before using an AI-generated answer",
    caption_text=caption(who(f, "AIWorkNext", "AI users; people who ticked only 'I do not use AI tools' left out"),
                         work_next.n),
    highlight=["Use as-is"],
), width="stretch")
shares = work_next.table.set_index("option")["share"]
if not work_next.hidden and {"Ask a coworker", "Search Stack Overflow"} <= set(shares.index):
    st.caption(
        f"Few people check with a coworker ({shares['Ask a coworker']:.0%}) or on Stack Overflow "
        f"({shares['Search Stack Overflow']:.0%}): checking AI is mostly done alone, by running the code "
        "or comparing it with the codebase."
    )

complex_t = option_shares(data, "AIComplex", order=COMPLEX_ORDER)
st.plotly_chart(scale_bars(
    complex_t, COMPLEX_ORDER, title="How well AI handles complex tasks",
    caption_text=caption(who(f, "AIComplex", "AI users"), complex_t.n), labels=COMPLEX_LABELS,
), width="stretch")

attribution = option_shares(data, "KnowledgeSourceAI", order=ATTRIBUTION_ORDER)
st.plotly_chart(scale_bars(
    attribution, ATTRIBUTION_ORDER,
    title="How important it is to know the source of an AI answer before trusting it",
    caption_text=caption(who(f, "KnowledgeSourceAI"), attribution.n),
    highlight=["Very important", "Important"],
), width="stretch")

# The mistakes that cost time
st.subheader("The AI mistakes that cost the most time")
disruption = option_shares(data, "Disruption", multi=True)
st.plotly_chart(bar_shares(
    disruption, title="AI mistakes that cost respondents or their team the most time in the past year",
    caption_text=caption(who(f, "Disruption", "AI users and non-users"), disruption.n),
    highlight=["Missing context", "Incorrect or stale internal knowledge"],
), width="stretch")
st.markdown(
    "In orange, the two mistakes that come from the context given to the AI and not from the AI model itself. "
    "This is the link with our message: the problem moved to giving the AI the right context."
)

# Comparison between groups
st.subheader("Do heavy users trust AI more?")
by = remembered_select("Compare respondents by", ["AI use intensity"] + [g for g in GROUPINGS if g != "AI use intensity"],
                       "ax3_group")
values, ns, order, cols = measures_by_group(data, by, MEASURES)
st.plotly_chart(heatmap(
    order, cols, values, ns, title=f"Trust and checks, by {by.lower()}",
    caption_text=caption(f"{who(f, 'AITrust, AIComplex, AIWorkNext, Disruption and KnowledgeSourceAI')}; "
                         "each cell has its own n (hover)", int(ns.iloc[:, 0].sum()) if len(ns) else 0),
), width="stretch")

st.subheader("What this shows and what it can't show")
st.markdown(
    "- It shows that respondents trust AI under conditions: most of them check the answer before using it.\n"
    "- It can't compare users and non-users on trust, because almost only AI users were asked.\n"
    "- \"Run it locally\" is what people say they do, not what they really do every time.\n"
    "- The respondents are volunteers, so these are shares of them and not of all developers."
)
footer()
