"""Global filters shared by every page (sidebar): World/France, role, experience, company size."""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.config import EXPERIENCE_LABELS, ORG_SIZE_ORDER

SCOPES = ("World", "France")


@dataclass(frozen=True)
class GlobalFilters:
    scope: str = "World"
    roles: tuple[str, ...] = ()
    experience: tuple[str, ...] = ()
    org_sizes: tuple[str, ...] = ()

    def is_default(self) -> bool:
        return self == GlobalFilters()


def apply_filters(df: pd.DataFrame, f: GlobalFilters) -> pd.DataFrame:
    """Keep only the respondents matching the filters. An empty selection means no filter."""
    mask = pd.Series(True, index=df.index)
    if f.scope == "France":
        mask &= df["in_france"]
    if f.roles:
        mask &= df["Role"].isin(f.roles)
    if f.experience:
        mask &= df["experience"].isin(f.experience)
    if f.org_sizes:
        mask &= df["OrgSize"].isin(f.org_sizes)
    return df[mask]


def describe(f: GlobalFilters) -> str:
    """Short text saying who is in the population, used in every caption."""
    parts = ["respondents in France" if f.scope == "France" else "respondents (all countries)"]
    if f.roles:
        parts.append("role: " + ", ".join(f.roles))
    if f.experience:
        parts.append("coding experience: " + ", ".join(f.experience))
    if f.org_sizes:
        parts.append("company size: " + ", ".join(f.org_sizes))
    return "; ".join(parts)


def filter_options(df: pd.DataFrame) -> dict[str, list[str]]:
    """Choices for the sidebar widgets, in a sensible order."""
    roles = df["Role"].value_counts().index.tolist()
    org = [o for o in ORG_SIZE_ORDER if o in set(df["OrgSize"].dropna())]
    return {"scope": list(SCOPES), "roles": roles, "experience": list(EXPERIENCE_LABELS), "org_sizes": org}
