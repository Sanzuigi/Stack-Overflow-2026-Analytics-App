"""Axis 2, the sources: where does work knowledge come from, and which sources do people trust?"""
import streamlit as st

from analysis.compare import GROUPINGS, heatmap
from analysis.sources import (SOURCES, rating_detail, rating_detail_chart, requirements_table, short,
                              sources_by_group, sources_chart, sources_used)
from src.charts import bar_shares
from src.metrics import caption, option_shares
from ui.common import AXES, footer, get_data, page_header, sidebar_filters, who


def remembered_select(label: str, options: list[str], key: str, format_func=str) -> str:
    """Selectbox that keeps its value when the reader changes page (same idea as the sidebar filters)."""
    saved = st.session_state.get(key, options[0])
    choice = st.selectbox(label, options, index=options.index(saved) if saved in options else 0,
                          format_func=format_func)
    st.session_state[key] = choice
    return choice


df = get_data()
f, data = sidebar_filters(df)
_, title, question = AXES[1]
page_header(f"Axis {title}", question)

# Main chart: the sources people use
table, n = sources_used(data)
st.plotly_chart(sources_chart(
    table, n,
    title="Sources used most often to answer a work question",
    caption_text=caption(who(f, "KnowledgeQ"), n, note="up to 5 sources each"),
), width="stretch")
st.caption("AI is not in the list of this question. Where AI comes in when people look for answers is on the "
           "main dashboard (Answers) and in axis 3.")

# What people need from each source
st.subheader("What people need from each source")
st.markdown(
    "For each source they use, people said how important it is that the information is accurate, recent, "
    "and that they can quickly check where it came from. Only the people who use a source rated it, "
    "so each cell has its own n (hover to see it)."
)
shares, ns = requirements_table(data)
rows = [short(s) for s in SOURCES]
st.plotly_chart(heatmap(
    rows, list(shares.columns), shares, ns,
    title="Share who say it is important or very important, for each source they use",
    caption_text=caption(f"{who(f, 'KnowledgeAcc, KnowledgeTime and KnowledgeSource')}, "
                         "only for the sources they picked in KnowledgeQ", int(ns.max().max()),
                         note="the biggest cell; each cell has its own n"),
), width="stretch")

source = remembered_select("Look at one source in detail", SOURCES, "ax2_source", format_func=short)
detail = rating_detail(data, source)
st.plotly_chart(rating_detail_chart(
    detail, title=f"{short(source)}: how important each requirement is",
    caption_text=caption(f"{who(f, 'the ratings of this source')}, only people who use it",
                         int(detail["n"].max())),
), width="stretch")

# What makes information trustworthy
st.subheader("What makes people trust what they find")
trust = option_shares(data, "AnswersTrust", multi=True)
st.plotly_chart(bar_shares(
    trust, title="What makes respondents trust information they find (top 3)",
    caption_text=caption(who(f, "AnswersTrust"), trust.n),
    highlight=["The information was referred to me by a human I trust directly",
               "The information has many citations, sources themselves don't matter as much as the ability to track down the origin"],
), width="stretch")

# Comparison between groups
st.subheader("Do different people use different sources?")
by = remembered_select("Compare respondents by", GROUPINGS, "ax2_group")
values, cell_ns, order, cols = sources_by_group(data, by)
st.plotly_chart(heatmap(
    order, cols, values, cell_ns,
    title=f"Share using each of the six most used sources, by {by.lower()}",
    caption_text=caption(f"{who(f, 'KnowledgeQ')}; n of each group on hover",
                         int(cell_ns.iloc[:, 0].sum()) if len(cell_ns.columns) else 0),
), width="stretch")

st.subheader("What this shows and what it can't show")
st.markdown(
    "- It shows where respondents **say** they look for work knowledge and what they expect from each source.\n"
    "- A source is only rated by the people who use it, so a high share for a small source is about its users, not about everyone.\n"
    "- \"Important\" is what people want, not what they get: it does not say if the source really is accurate or easy to check.\n"
    "- The respondents are volunteers, so these are shares of them and not of all developers."
)
footer()
