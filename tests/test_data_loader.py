"""Tests of the download/loading step. No real download: urlopen is replaced by a fake."""
import io

import pandas as pd
import pytest

from src import data_loader


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


def fake_urlopen(content: bytes, calls: list):
    def _open(request):
        calls.append(request.full_url)
        return FakeResponse(content)
    return _open


def test_existing_file_is_not_downloaded_again(tmp_path, monkeypatch):
    target = tmp_path / "2026" / "survey_results_public.csv"
    target.parent.mkdir(parents=True)
    target.write_text("ResponseId\n1\n")
    calls = []
    monkeypatch.setattr(data_loader.urllib.request, "urlopen", fake_urlopen(b"", calls))

    assert data_loader.ensure_file("public", 2026, tmp_path) == target
    assert calls == []


def test_missing_file_is_downloaded_from_media_url(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(data_loader.urllib.request, "urlopen", fake_urlopen(b"ResponseId,Age\n1,25\n", calls))

    path = data_loader.ensure_file("public", 2026, tmp_path)

    assert path.read_text() == "ResponseId,Age\n1,25\n"
    assert calls[0].startswith("https://media.githubusercontent.com/")
    assert not path.with_suffix(".csv.part").exists()


def test_lfs_pointer_is_refused(tmp_path, monkeypatch):
    pointer = b"version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 123\n"
    monkeypatch.setattr(data_loader.urllib.request, "urlopen", fake_urlopen(pointer, []))

    with pytest.raises(RuntimeError):
        data_loader.ensure_file("public", 2026, tmp_path)
    assert not (tmp_path / "2026" / "survey_results_public.csv").exists()


def test_load_survey_reads_the_csv(tmp_path):
    target = tmp_path / "2026" / "survey_results_public.csv"
    target.parent.mkdir(parents=True)
    target.write_text("ResponseId,Country\n1,France\n2,Germany\n")

    df = data_loader.load_survey(2026, tmp_path)

    assert isinstance(df, pd.DataFrame)
    assert list(df["Country"]) == ["France", "Germany"]


def test_only_wanted_columns_are_read_unless_asked(tmp_path):
    target = tmp_path / "2026" / "survey_results_public.csv"
    target.parent.mkdir(parents=True)
    target.write_text("ResponseId,Country,Age,AIImpact_1\n1,France,25,Useful\n")

    df = data_loader.load_survey(2026, tmp_path)
    assert "Country" in df and "AIImpact_1" in df  # listed column and matrix prefix
    assert "Age" not in df                          # not used by the app

    assert "Age" in data_loader.load_survey(2026, tmp_path, all_columns=True)


def test_data_dir_can_be_overridden(tmp_path, monkeypatch):
    monkeypatch.setenv("SO_DATA_DIR", str(tmp_path))
    assert data_loader.data_dir() == tmp_path
