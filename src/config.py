from pathlib import Path

TENANTS = {
    "nortverde": "NorteVerde Logística S.A.",
    "aurora": "Construtora Aurora Engenharia Ltda.",
    "vitalys": "Vitalys Saúde S.A.",
}

TENANT_DIRS = {
    "nortverde": "nortverde-logistica",
    "aurora": "construtora-aurora",
    "vitalys": "vitalys-saude",
}

DOCUMENTS_BASE = Path("documentos")
CHROMA_DIR = Path("data/chroma")
LOGS_DIR = Path("logs")

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
TOP_K = 5

ANTHROPIC_MODEL = "claude-haiku-4-5-20251001"