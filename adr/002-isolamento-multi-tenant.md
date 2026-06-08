# ADR 002 — Isolamento Multi-Tenant

**Problema:** Como garantir que colaboradores de uma empresa nunca recebam informações de outra empresa, mesmo sob inputs adversariais?

**Contexto e restrições:**
- Vazamento entre tenants é falha crítica (seção 4.3 do briefing)
- Infraestrutura compartilhada entre os três clientes

**Opções consideradas:**

| Opção | Trade-off |
|---|---|
| Coleção separada por tenant | Isolamento por construção — bug de código não cruza dados |
| Coleção única com filtro `tenant_id` | Um bug no filtro = vazamento crítico; difícil de auditar |
| Bancos de dados separados | Máximo isolamento, alta complexidade operacional |

**Decisão:** Coleção ChromaDB separada por tenant. O `tenant_id` é validado contra uma allowlist antes de qualquer operação. O nome da coleção é derivado do `tenant_id` — uma query nunca pode cruzar para outra coleção por erro de filtro ou por injeção no input.

**Consequências aceitas:**
- Ganha: isolamento auditável e coberto por testes em `tests/test_isolation.py`
- Abre mão: levemente mais memória por manter N índices separados — irrelevante na escala atual