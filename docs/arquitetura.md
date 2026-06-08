# Arquitetura do Sistema

## Visão Geral

Sistema RAG (Retrieval-Augmented Generation) multi-tenant para atendimento de dúvidas internas de RH.

## Diagrama de Componentes

```
┌─────────────────────────────────────────────────────────────┐
│                        CLI  (src/cli.py)                    │
│          python -m src.cli  ingest | query --tenant X       │
└───────────────────┬─────────────────────┬───────────────────┘
                    │                     │
          ┌─────────▼──────┐    ┌─────────▼──────────────────┐
          │   Ingestor      │    │   Agent  (src/agent.py)    │
          │ (ingestor.py)  │    └──────┬──────────┬──────────┘
          └────────┬───────┘           │          │
                   │          ┌────────▼───┐  ┌───▼────────────┐
          ┌────────▼───────┐  │ Retriever  │  │ Anthropic API  │
          │   Parsers       │  │(retriever  │  │ Claude Haiku   │
          │ (parsers.py)   │  │  .py)      │  │ 4.5            │
          │ PDF/DOCX/XLSX  │  └────────┬───┘  └────────────────┘
          │ MD / TXT       │           │
          └────────┬───────┘           │
                   │                   │
          ┌────────▼───────────────────▼──────────────────────┐
          │             ChromaDB  (data/chroma/)               │
          │   nortverde_docs  |  aurora_docs  |  vitalys_docs  │
          │   Embedding: all-MiniLM-L6-v2 (ONNX, sem GPU)     │
          └────────────────────────────┬──────────────────────┘
                                       │
                             ┌─────────▼──────────┐
                             │  Logger             │
                             │  logs/YYYY-MM-DD    │
                             │  .jsonl (append)    │
                             └────────────────────┘
```

## Fluxo de Ingestão

1. `python -m src.cli ingest --tenant nortverde`
2. Parsers leem arquivos de `documentos/nortverde-logistica/`
3. Texto dividido em chunks de 800 chars com 150 de overlap
4. ID determinístico por chunk: `{tenant}::{arquivo}::chunk_{i}`
5. ChromaDB faz `upsert` — idempotente por construção

## Fluxo de Atendimento

1. `python -m src.cli query --tenant nortverde "Qual é a política de férias?"`
2. `tenant_id` validado contra allowlist de tenants conhecidos
3. `retriever.py` busca top-5 chunks semânticos **apenas** na coleção `nortverde_docs`
4. Chunks montados como contexto no system prompt
5. Claude Haiku gera resposta em português citando fontes
6. Interação logada em JSON Lines

## Isolamento Multi-Tenant

Cada empresa possui uma coleção ChromaDB independente. Não há filtros condicionais — as coleções são fisicamente separadas. Um erro de lógica no código **não pode** cruzar dados entre tenants.

```
nortverde_docs  →  contém apenas documentos de NorteVerde
aurora_docs     →  contém apenas documentos de Construtora Aurora
vitalys_docs    →  contém apenas documentos de Vitalys Saúde
```

Verificado explicitamente por 5 testes em `tests/test_isolation.py`.