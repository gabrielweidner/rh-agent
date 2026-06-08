import pytest
from pathlib import Path
from src.parsers import parse_document, parse_txt, parse_md


def test_parse_txt_returns_content(tmp_path):
    f = tmp_path / "test.txt"
    f.write_text("Férias: 30 dias por ano.", encoding="utf-8")
    assert parse_txt(f) == "Férias: 30 dias por ano."


def test_parse_md_returns_content(tmp_path):
    f = tmp_path / "test.md"
    f.write_text("# Política\nConteúdo importante.", encoding="utf-8")
    result = parse_md(f)
    assert "Política" in result
    assert "Conteúdo importante." in result


def test_parse_document_dispatches_txt(tmp_path):
    f = tmp_path / "doc.txt"
    f.write_text("conteúdo", encoding="utf-8")
    assert parse_document(f) == "conteúdo"


def test_parse_document_dispatches_md(tmp_path):
    f = tmp_path / "doc.md"
    f.write_text("# título", encoding="utf-8")
    assert "título" in parse_document(f)


def test_parse_document_raises_for_unknown_extension(tmp_path):
    f = tmp_path / "doc.xyz"
    f.write_text("x", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported"):
        parse_document(f)