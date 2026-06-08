import pytest
from pathlib import Path
import chromadb
from src.ingestor import _chunk_text, ingest_tenant, get_collection


def test_chunk_text_splits_large_text():
    text = "a" * 2000
    chunks = _chunk_text(text, size=800, overlap=150)
    assert len(chunks) > 1


def test_chunk_text_preserves_overlap():
    text = "a" * 2000
    chunks = _chunk_text(text, size=800, overlap=150)
    assert chunks[0][-150:] == chunks[1][:150]


def test_chunk_text_short_text_returns_single_chunk():
    assert _chunk_text("texto curto", size=800, overlap=150) == ["texto curto"]


def test_ingest_creates_chunks(tmp_path, tmp_chroma_dir):
    doc_dir = tmp_path / "nortverde-logistica"
    doc_dir.mkdir()
    (doc_dir / "ferias.txt").write_text(
        "Política de férias: colaboradores têm direito a 30 dias após 12 meses.",
        encoding="utf-8",
    )
    count = ingest_tenant("nortverde", chroma_dir=tmp_chroma_dir, documents_base=tmp_path)
    assert count >= 1


def test_ingest_idempotent(tmp_path, tmp_chroma_dir):
    doc_dir = tmp_path / "nortverde-logistica"
    doc_dir.mkdir()
    (doc_dir / "ferias.txt").write_text("Férias: 30 dias.", encoding="utf-8")

    count1 = ingest_tenant("nortverde", chroma_dir=tmp_chroma_dir, documents_base=tmp_path)
    count2 = ingest_tenant("nortverde", chroma_dir=tmp_chroma_dir, documents_base=tmp_path)

    assert count1 == count2

    client = chromadb.PersistentClient(path=str(tmp_chroma_dir))
    col = get_collection(client, "nortverde")
    assert col.count() == count1  # no duplicates


def test_ingest_unknown_tenant_raises(tmp_path, tmp_chroma_dir):
    with pytest.raises(ValueError, match="Unknown tenant"):
        ingest_tenant("empresa_inexistente", chroma_dir=tmp_chroma_dir, documents_base=tmp_path)