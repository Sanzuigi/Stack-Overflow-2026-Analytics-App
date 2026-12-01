"""Streamlit side of the common core. This is the only shared module that imports Streamlit.

- get_data(): cached with st.cache_data, so the survey is downloaded and read only once.
- sidebar_filters(): global filters, kept in st.session_state so they follow the reader between pages.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import MIN_N, YEAR
from src.data_cleaning import prepare
from src.data_loader import load_survey
from src.filters import GlobalFilters, apply_filters, describe, filter_options
from src.metrics import VOLUNTEER_NOTE, Share, caption, format_share

AXES = [
    ("pages/1_The_people.py", "1. The people", "Who struggles most to find the knowledge they need?"),
    ("pages/2_The_sources.py", "2. The sources", "Where does work knowledge come from, and which sources do people trust?"),
    ("pages/3_AI_as_a_source.py", "3. AI as a source", "Can AI be trusted as a source, and what do people check before using it?"),
    ("pages/4_The_organisation.py", "4. The organisation", "How do employers equip, govern and pay for AI, and who controls what it sees?"),
    ("pages/5_The_work_itself.py", "5. The work itself", "Is work actually better? Satisfaction, ease, and which tasks AI helps with."),
]

# session_state keys of the global filters and their default values
_DEFAULTS = {"scope": "World", "roles": [], "experience": [], "org_sizes": []}


@st.cache_data(show_spinner="Loading the 2026 survey (the first run downloads about 120 MB)...")
def get_data() -> pd.DataFrame:
    """Raw file -> cleaned common dataset. Cached for the whole app and every reader."""
    return prepare(load_survey(YEAR))


def _init_state() -> None:
    for name, default in _DEFAULTS.items():
        st.session_state.setdefault(f"gf_{name}", default)
        # Streamlit forgets or resets widget values when the reader changes page,
        # so on every run each widget is refilled from the saved value (gf_*).
        st.session_state[f"_w_{name}"] = st.session_state[f"gf_{name}"]


def _save(name: str) -> None:
    st.session_state[f"gf_{name}"] = st.session_state[f"_w_{name}"]


def _reset() -> None:
    for name, default in _DEFAULTS.items():
        st.session_state[f"gf_{name}"] = default
        st.session_state[f"_w_{name}"] = default


def sidebar_filters(df: pd.DataFrame) -> tuple[GlobalFilters, pd.DataFrame]:
    """Draw the global filters in the sidebar. Returns the filters and the filtered data."""
    _init_state()
    opts = filter_options(df)
    with st.sidebar:
        st.subheader("Filters (all pages)")
        st.radio("Respondents", opts["scope"], key="_w_scope", on_change=_save, args=("scope",), horizontal=True)
        st.multiselect("Role", opts["roles"], key="_w_roles", on_change=_save, args=("roles",),
                       placeholder="All roles")
        st.multiselect("Coding experience", opts["experience"], key="_w_experience", on_change=_save,
                       args=("experience",), placeholder="All levels")
        st.multiselect("Company size", opts["org_sizes"], key="_w_org_sizes", on_change=_save,
                       args=("org_sizes",), placeholder="All sizes")
        st.button("Reset filters", on_click=_reset)

    f = GlobalFilters(
        scope=st.session_state["gf_scope"],
        roles=tuple(st.session_state["gf_roles"]),
        experience=tuple(st.session_state["gf_experience"]),
        org_sizes=tuple(st.session_state["gf_org_sizes"]),
    )
    filtered = apply_filters(df, f)
    st.sidebar.caption(f"{len(filtered):,} of {len(df):,} respondents match these filters ({YEAR}).")
    if len(filtered) < MIN_N:
        st.sidebar.warning(f"Fewer than {MIN_N} respondents match: the figures are hidden.")
    return f, filtered


def who(f: GlobalFilters, column: str, note: str = "") -> str:
    """'Who' part of a caption: the filters plus the question the base comes from."""
    text = f"{describe(f)} who answered {column}"
    return f"{text} ({note})" if note else text


def kpi_tile(label: str, s: Share, who_text: str, help_text: str = "") -> None:
    with st.container(border=True):
        st.markdown(f"**{label}**", help=help_text or None)  # full label, st.metric would cut it
        st.metric(label, format_share(s), label_visibility="collapsed")
        st.caption(caption(who_text, s.n))


def page_header(title: str, question: str) -> None:
    st.title(title)
    st.markdown(f"**Question for the sponsor:** {question}")


def footer() -> None:
    st.divider()
    st.caption(f"Stack Overflow Developer Survey {YEAR}. {VOLUNTEER_NOTE} Shares based on fewer than 50 respondents are hidden.")


def axis_placeholder(number: int) -> None:
    """Temporary page until the axis branch is merged."""
    path, title, question = AXES[number - 1]
    df = get_data()
    sidebar_filters(df)
    page_header(f"Axis {title}", question)
    st.info(f"This axis is built on the branch axis-{number} and will replace this page when it is merged into main.")
    footer()
