# retriever.py

from pathlib import Path
import chromadb
from .config import TENANTS, CHROMA_DIR, TOP_K
from .ingestor import get_collection


def retrieve(
    tenant_id: str,
    query: str,
    top_k: int = TOP_K,
    chroma_dir: Path = CHROMA_DIR,
) -> list[dict]:
    if tenant_id not in TENANTS:
        raise ValueError(f"Unknown tenant: {tenant_id}")

    client = chromadb.PersistentClient(path=str(chroma_dir))
    collection = get_collection(client, tenant_id)

    n = min(top_k, collection.count())
    if n == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=n,
        include=["documents", "metadatas", "distances"],
    )

    return [
        {
            "text": doc,
            "source_file": meta["source_file"],
            "tenant": meta["tenant"],
            "distance": dist,
        }
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        )
    ]