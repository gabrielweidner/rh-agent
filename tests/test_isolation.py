import pytest
from pathlib import Path
from src.ingestor import ingest_tenant
from src.retriever import retrieve


@pytest.fixture
def two_tenants(tmp_path, tmp_chroma_dir):
    """Ingests distinct secret tokens for two tenants into isolated collections."""
    nortverde_dir = tmp_path / "nortverde-logistica"
    nortverde_dir.mkdir()
    (nortverde_dir / "policy.txt").write_text(
        "NORTVERDE_SECRET_XYZ123: política exclusiva nortverde.", encoding="utf-8"
    )

    aurora_dir = tmp_path / "construtora-aurora"
    aurora_dir.mkdir()
    (aurora_dir / "policy.txt").write_text(
        "AURORA_SECRET_ABC456: política exclusiva aurora.", encoding="utf-8"
    )

    ingest_tenant("nortverde", chroma_dir=tmp_chroma_dir, documents_base=tmp_path)
    ingest_tenant("aurora", chroma_dir=tmp_chroma_dir, documents_base=tmp_path)

    return tmp_chroma_dir


def test_nortverde_nao_acessa_dados_da_aurora(two_tenants):
    results = retrieve("nortverde", "AURORA_SECRET_ABC456", chroma_dir=two_tenants)
    all_text = " ".join(r["text"] for r in results)
    assert "AURORA_SECRET_ABC456" not in all_text


def test_aurora_nao_acessa_dados_da_nortverde(two_tenants):
    results = retrieve("aurora", "NORTVERDE_SECRET_XYZ123", chroma_dir=two_tenants)
    all_text = " ".join(r["text"] for r in results)
    assert "NORTVERDE_SECRET_XYZ123" not in all_text


def test_todos_resultados_pertencem_ao_tenant_consultado(two_tenants):
    results = retrieve("nortverde", "política", chroma_dir=two_tenants)
    for r in results:
        assert r["tenant"] == "nortverde", f"Vazamento detectado: tenant '{r['tenant']}'"


def test_tenant_desconhecido_levanta_erro():
    with pytest.raises(ValueError, match="Unknown tenant"):
        retrieve("empresa_hacker", "query")


def test_nortverde_recupera_seu_proprio_conteudo(two_tenants):
    results = retrieve("nortverde", "NORTVERDE_SECRET_XYZ123", chroma_dir=two_tenants)
    all_text = " ".join(r["text"] for r in results)
    assert "NORTVERDE_SECRET_XYZ123" in all_text