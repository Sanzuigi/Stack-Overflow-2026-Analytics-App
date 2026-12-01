"""Axis 4, the organisation: how do employers equip, govern and pay for AI, and who controls what it sees?"""
import streamlit as st

from analysis.compare import GROUPINGS, bar_by_group, heatmap, measures_by_group, scale_bars, share_by
from analysis.organisation import (AIUSE_ORDER, AIUSE_SHORT, BUDGET_ORDER, CONTEXT_LATE, CONTROL_ORDER,
                                   CONTROL_SHORT, MEASURES, RETAIN_ORDER)
from src.charts import bar_shares
from src.metrics import caption, format_share, option_shares
from ui.common import AXES, footer, get_data, page_header, sidebar_filters, who
from analysis.people import late_share


def remembered_select(label: str, options: list[str], key: str) -> str:
    """Selectbox that keeps its value when the reader changes page (same idea as the sidebar filters)."""
    saved = st.session_state.get(key, options[0])
    choice = st.selectbox(label, options, index=options.index(saved) if saved in options else 0)
    st.session_state[key] = choice
    return choice


df = get_data()
f, data = sidebar_filters(df)
_, title, question = AXES[3]
page_header(f"Axis {title}", question)

# Main chart: how AI is run in the organisation
order = AIUSE_ORDER + ["Not sure"]
use = option_shares(data, "AIUse", order=order)
st.plotly_chart(scale_bars(
    use, order, title="How AI is used in the respondents' organisations",
    caption_text=caption(who(f, "AIUse", "AI users and non-users"), use.n),
    highlight=[AIUSE_ORDER[3]], labels=AIUSE_SHORT,
), width="stretch")

# Link with the context problem
st.subheader("Does the way AI is run change the context problem?")
st.markdown(
    "AIUse and ContextFreq were both seen by AI users and non-users, so for each way of running AI we can "
    "look at the share of people who find important context too late."
)
groups = data["AIUse"]
link = share_by(data, groups, AIUSE_ORDER, CONTEXT_LATE)
overall = late_share(data[data["AIUse"].isin(AIUSE_ORDER)])
st.plotly_chart(bar_by_group(
    [AIUSE_SHORT[g] for g in link["group"]], link["share"].tolist(), link["n"].tolist(),
    title="Share who find important context too late, by how their organisation runs AI",
    caption_text=caption(f"{who(f, 'AIUse and ContextFreq')}; n of each group next to its bar", overall.n,
                         note='"Often" or "Very often"'),
    x_title="% who find context too late often or very often",
    reference=overall.share, reference_label=f"all: {format_share(overall)}",
), width="stretch")
st.caption("This is a link between two answers. Organisations that measure AI use can also be bigger, "
           "busier or in other sectors; it does not show that measuring AI use causes the problem.")

# Who controls what the AI sees
st.subheader("Who controls what the AI sees and remembers")
control = option_shares(data, "KnowAgentTrust", order=CONTROL_ORDER)
st.plotly_chart(scale_bars(
    control, CONTROL_ORDER, title="Control over the work information the AI uses",
    caption_text=caption(who(f, "KnowAgentTrust", "AI users and non-users"), control.n),
    highlight=[CONTROL_ORDER[0]], labels=CONTROL_SHORT,
), width="stretch")

retain = option_shares(data, "AIRetain", order=RETAIN_ORDER)
st.plotly_chart(scale_bars(
    retain, RETAIN_ORDER, title="Who should control what AI remembers about your work",
    caption_text=caption(who(f, "AIRetain", "AI users"), retain.n), highlight=["Just me"],
), width="stretch")

control_link = share_by(data, data["KnowAgentTrust"], CONTROL_ORDER[:5], CONTEXT_LATE)
st.plotly_chart(bar_by_group(
    [CONTROL_SHORT[g] for g in control_link["group"]], control_link["share"].tolist(), control_link["n"].tolist(),
    title="Share who find context too late, by who controls what the AI sees (AI users)",
    caption_text=caption(f"{who(f, 'KnowAgentTrust and ContextFreq')}; n of each group next to its bar",
                         int(control_link["n"].sum())),
    x_title="% who find context too late often or very often",
), width="stretch")

# Money and governance
st.subheader("How organisations govern and pay for AI")
token = option_shares(data, "AIToken", multi=True)
st.plotly_chart(bar_shares(
    token, title="What the organisation has done about AI usage and spending",
    caption_text=caption(who(f, "AIToken"), token.n),
    highlight=["Set limits on AI tool or model usage or spending"],
), width="stretch")

adopt = option_shares(data, "AIAdopt", multi=True)
st.plotly_chart(bar_shares(
    adopt, title="What matters most to adopt or keep an AI tool (top 3, the 8 most chosen)",
    caption_text=caption(who(f, "AIAdopt"), adopt.n), top=8,
    highlight=["The tool produces useful and accurate results"],
), width="stretch")

budget = option_shares(data, "TechBudget", order=BUDGET_ORDER)
st.plotly_chart(scale_bars(
    budget, BUDGET_ORDER, title="Department budget in the last budget cycle",
    caption_text=caption(who(f, "TechBudget"), budget.n),
), width="stretch")

# Comparison between groups
st.subheader("Do organisations differ?")
by = remembered_select("Compare respondents by", ["Company size"] + [g for g in GROUPINGS if g != "Company size"],
                       "ax4_group")
values, ns, order, cols = measures_by_group(data, by, MEASURES)
st.plotly_chart(heatmap(
    order, cols, values, ns, title=f"How AI is run, by {by.lower()}",
    caption_text=caption(f"{who(f, 'AIUse, AIToken, TechBudget and KnowAgentTrust')}; "
                         "'Not sure' and 'I don't know' left out; each cell has its own n (hover)",
                         int(ns.iloc[:, 0].sum()) if len(ns) else 0),
), width="stretch")

st.subheader("What this shows and what it can't show")
st.markdown(
    "- It shows how respondents describe their organisation: the organisation itself did not answer.\n"
    "- Two people from the same company can answer differently, and big companies are counted once per respondent.\n"
    "- The links with ContextFreq are links between answers, not causes.\n"
    "- The respondents are volunteers, so these are shares of them and not of all developers."
)
footer()
