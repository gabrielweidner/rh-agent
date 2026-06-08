# Agente de RH Multi-Tenant

Assistente conversacional baseado em RAG para atendimento de dúvidas internas de RH. Suporta três empresas-cliente com isolamento estrito de dados entre tenants.

## Requisitos

- Python 3.11+
- Chave de API Anthropic (`ANTHROPIC_API_KEY`)

## Setup

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Configurar variável de ambiente
cp .env.example .env
# editar .env e adicionar ANTHROPIC_API_KEY=sk-ant-...

# 3. Ingerir documentos
# (primeira execução faz download do modelo de embedding ~90MB)
python -m src.cli ingest

# 4. Fazer perguntas
python -m src.cli query --tenant nortverde "Quantos dias de férias tenho direito?"
python -m src.cli query --tenant aurora "Qual é a política de home office?"
python -m src.cli query --tenant vitalys "Como solicito reembolso de um curso?"
```

## Tenants disponíveis

| ID | Empresa |
|---|---|
| `nortverde` | NorteVerde Logística S.A. |
| `aurora` | Construtora Aurora Engenharia Ltda. |
| `vitalys` | Vitalys Saúde S.A. |

## Comandos

```bash
# Ingerir todos os tenants
python -m src.cli ingest

# Ingerir tenant específico
python -m src.cli ingest --tenant aurora

# Fazer uma pergunta
python -m src.cli query --tenant <id> "sua pergunta aqui"
```

## Testes

```bash
python -m pytest tests/ -v
```

Os testes de isolamento em `tests/test_isolation.py` verificam explicitamente que dados de um tenant não vazam para outro.

## Custo estimado

Modelo: `claude-haiku-4-5-20251001`

| Métrica | Valor |
|---|---|
| Custo por query | ~$0,0022 |
| 5.000 queries/mês por empresa | ~$11,00/mês |
| 3 empresas (15.000 queries/mês) | ~$33,00/mês |

*Baseado em ~1.200 tokens de entrada + ~300 tokens de saída por query.*

## Arquitetura

Ver [docs/arquitetura.md](docs/arquitetura.md) e decisões técnicas em [adr/](adr/).

## Logs

Cada interação é registrada em `logs/YYYY-MM-DD.jsonl`. Exemplo em [logs-exemplo/](logs-exemplo/).

## Decisões técnicas

| ADR | Decisão |
|---|---|
| [001](adr/001-camada-informacao.md) | ChromaDB local, coleção por tenant |
| [002](adr/002-isolamento-multi-tenant.md) | Isolamento estrutural — coleções separadas |
| [003](adr/003-modelo-linguagem.md) | Claude Haiku 4.5 — custo/latência/português |
| [004](adr/004-estrategia-recuperacao.md) | Busca semântica top-5, embedding MiniLM local |
| [005](adr/005-formato-logging.md) | JSON Lines diário, append-only |