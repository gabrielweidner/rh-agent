from pathlib import Path
import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from .config import TENANTS, TENANT_DIRS, DOCUMENTS_BASE, CHROMA_DIR, CHUNK_SIZE, CHUNK_OVERLAP
from .parsers import parse_document


def _chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    if len(text) <= size:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start += size - overlap
    return chunks


def get_collection(client, tenant_id: str):
    return client.get_or_create_collection(
        name=f"{tenant_id}_docs",
        embedding_function=DefaultEmbeddingFunction(),
        metadata={"tenant": tenant_id},
    )


def ingest_tenant(
    tenant_id: str,
    chroma_dir: Path = CHROMA_DIR,
    documents_base: Path = DOCUMENTS_BASE,
) -> int:
    if tenant_id not in TENANTS:
        raise ValueError(f"Unknown tenant: {tenant_id}")

    client = chromadb.PersistentClient(path=str(chroma_dir))
    collection = get_collection(client, tenant_id)

    doc_dir = documents_base / TENANT_DIRS[tenant_id]
    total = 0

    for file_path in sorted(doc_dir.iterdir()):
        if not file_path.is_file():
            continue
        try:
            text = parse_document(file_path)
        except ValueError as e:
            print(f"  [SKIP] {file_path.name}: {e}")
            continue

        chunks = _chunk_text(text)
        if not chunks:
            continue

        ids = [f"{tenant_id}::{file_path.name}::chunk_{i}" for i in range(len(chunks))]
        metadatas = [
            {"tenant": tenant_id, "source_file": file_path.name, "chunk_index": i}
            for i in range(len(chunks))
        ]

        collection.upsert(ids=ids, documents=chunks, metadatas=metadatas)
        total += len(chunks)
        print(f"  [OK] {file_path.name}: {len(chunks)} chunks")

    return total