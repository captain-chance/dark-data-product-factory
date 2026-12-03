"""Run with `pytest agents/intake/test_agent.py` (no LLM calls)."""

import importlib.util
from pathlib import Path


def _intake():
    spec = importlib.util.spec_from_file_location("intake_agent", Path(__file__).parent / "agent.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_catalog_lists_tables_columns_rows_and_samples(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "parkings.csv").write_text("parking_id,naam\n1,Ladeuze\n2,Bruul\n3,Kessel-Lo\n4,Heilig Hart\n")
    out = _intake().catalog(tmp_path)
    assert "parkings (4 rows)" in out
    assert "parking_id" in out and "naam" in out
    assert "Ladeuze" in out and "Kessel-Lo" in out and "Heilig Hart" not in out  # 3 sample rows


def test_build_puts_request_and_catalog_in_instructions(monkeypatch, tmp_path):
    monkeypatch.setenv("LLM_API_KEY", "test")
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "weer.csv").write_text("datum,neerslag_mm\n2025-01-01,1.2\n")
    (tmp_path / "input").mkdir()
    (tmp_path / "input" / "issue.md").write_text("Hoeveel fietsers rijden er door de Brusselsestraat?")
    instructions = _intake().build(tmp_path).instructions
    assert "Brusselsestraat" in instructions
    assert "weer (1 rows)" in instructions
