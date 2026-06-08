# ADR 004 — Estratégia de Recuperação de Contexto

**Problema:** Como selecionar os trechos de documentos mais relevantes para cada pergunta?

**Contexto e restrições:**
- Latência P95 < 8s limita estratégias complexas
- Documentos mistos: linguagem natural e tabular (XLSX)

**Opções consideradas:**

| Estratégia | Trade-off |
|---|---|
| Busca semântica simples (top-k cosine) | Rápida, boa para linguagem natural |
| Busca híbrida (semântica + BM25) | Melhor recall, ~2× mais latência |
| Reranking com cross-encoder | Alta precisão, 3–5× mais latência |

**Decisão:** Busca semântica com top-5 chunks. Embedding local via `DefaultEmbeddingFunction` do ChromaDB (modelo `all-MiniLM-L6-v2`, ~90MB, executa via ONNX Runtime sem GPU). Chunks de 800 chars com 150 de overlap.

**Consequências aceitas:**
- Ganha: latência ~1–2s para retrieval, zero custo de embedding
- Abre mão: recall levemente inferior em buscas por termos exatos — mitigável com busca híbrida em versão futura