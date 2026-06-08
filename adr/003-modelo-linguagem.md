# ADR 003 — Modelo de Linguagem

**Problema:** Qual modelo LLM usar para geração de respostas?

**Contexto e restrições:**
- Latência P95 < 8s em execução local/API
- Resposta em português com citação de fontes
- Custo deve ser documentado

**Opções consideradas:**

| Modelo | Input (1M tokens) | Output (1M tokens) | Latência P95 estimada |
|---|---|---|---|
| claude-haiku-4-5-20251001 | $0,80 | $4,00 | ~2–4s |
| gpt-4o-mini | $0,15 | $0,60 | ~2–3s |
| Ollama llama3.2 (local) | $0 | $0 | 8–15s (requer GPU) |
| claude-sonnet-4-6 | $3,00 | $15,00 | ~3–5s |

**Decisão:** `claude-haiku-4-5-20251001`. Equilíbrio entre custo, latência e qualidade em português. Sem requisito de GPU.

**Estimativa de custo:**
- Query típica: ~1.200 tokens de entrada + ~300 tokens de saída
- Por query: (1.200 × $0,0000008) + (300 × $0,000004) ≈ **$0,0022**
- 5.000 queries/mês por empresa: **~$11/mês por empresa**
- 3 empresas (15.000 queries/mês): **~$33/mês total**

**Consequências aceitas:**
- Ganha: resposta consistente em português, latência dentro do P95
- Abre mão: dependência de API externa — mitigável com cache de respostas recorrentes futuramente