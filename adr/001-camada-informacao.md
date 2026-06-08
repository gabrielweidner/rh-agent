# ADR 001 — Camada de Informação

**Problema:** Como armazenar e recuperar o conteúdo dos documentos de forma eficiente e relevante para perguntas em linguagem natural?

**Contexto e restrições:**
- Documentos em 5 formatos heterogêneos (PDF, DOCX, XLSX, MD, TXT)
- Execução local, sem infraestrutura externa obrigatória
- Isolamento por tenant é requisito crítico

**Opções consideradas:**

| Opção | Trade-off |
|---|---|
| ChromaDB, coleção por tenant | Simples, local, isolamento estrutural, Python-native |
| PostgreSQL + pgvector | Mais robusto, requer instância Postgres, overhead de setup |
| Qdrant cloud | Alta performance, cria dependência externa e custo variável |
| FAISS | Rápido, mas sem persistência nativa nem suporte a metadados |

**Decisão:** ChromaDB com coleção separada por tenant (`{tenant_id}_docs`), persistido localmente em `data/chroma/`. Chunks de 800 caracteres com 150 de overlap. IDs determinísticos (`{tenant}::{arquivo}::chunk_{i}`) garantem idempotência no upsert.

**Consequências aceitas:**
- Ganha: zero infraestrutura, isolamento por construção, setup em 1 comando
- Abre mão: escalabilidade horizontal limitada — aceitável para 5k queries/mês