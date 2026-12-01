"""Download the survey files once, then load them.

The data is never committed. On a fresh clone, the first call downloads the
files from the official Stack Overflow archive into data/raw/<year>/.
Set the SO_DATA_DIR environment variable to use another folder.
"""
from __future__ import annotations

import os
import urllib.request
from pathlib import Path

import pandas as pd

from src import config

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = REPO_ROOT / "data" / "raw"

_ARCHIVE = "StackExchange/Survey/main/packages/archive"

# (year, kind) -> (path inside the data folder, download url)
# Both files are stored with Git LFS, so they must come from media.githubusercontent.com:
# the "raw" link only returns a small pointer file.
SOURCES = {
    (2026, "public"): (
        "2026/survey_results_public.csv",
        f"https://media.githubusercontent.com/media/{_ARCHIVE}/2026/survey_results_public.csv",
    ),
    (2026, "schema"): (
        "2026/survey_results_schema.csv",
        f"https://media.githubusercontent.com/media/{_ARCHIVE}/2026/survey_results_schema.csv",
    ),
}


def data_dir() -> Path:
    """Folder where the survey files are stored."""
    return Path(os.environ.get("SO_DATA_DIR", DEFAULT_DATA_DIR))


def _is_lfs_pointer(path: Path) -> bool:
    with open(path, "rb") as f:
        return f.read(40).startswith(b"version https://git-lfs")


def ensure_file(kind: str, year: int = 2026, directory: Path | None = None) -> Path:
    """Return the local path of a survey file, downloading it first if it is missing."""
    rel, url = SOURCES[(year, kind)]
    path = Path(directory or data_dir()) / rel
    if path.exists():
        return path

    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    request = urllib.request.Request(url, headers={"User-Agent": "so-survey-analytics-app"})
    with urllib.request.urlopen(request) as response, open(tmp, "wb") as out:
        while chunk := response.read(1 << 20):
            out.write(chunk)

    if _is_lfs_pointer(tmp):
        tmp.unlink()
        raise RuntimeError(f"{url} returned a Git LFS pointer instead of the data file.")
    tmp.replace(path)  # only a complete download gets the final name
    return path


def load_survey(year: int = 2026, directory: Path | None = None, all_columns: bool = False) -> pd.DataFrame:
    """Answers of the survey, one row per valid respondent.

    By default only the columns listed in src/config.py are read (the app needs about 100 of 212).
    Use all_columns=True in a notebook to explore everything.
    """
    usecols = None if all_columns else config.is_wanted
    return pd.read_csv(ensure_file("public", year, directory), usecols=usecols, low_memory=False)


def load_schema(year: int = 2026, directory: Path | None = None) -> pd.DataFrame:
    """Questions of the survey. The file is not clean UTF-8, so bad bytes are replaced."""
    return pd.read_csv(
        ensure_file("schema", year, directory),
        encoding="utf-8-sig",
        encoding_errors="replace",
    )
