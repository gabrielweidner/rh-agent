# ADR 005 — Formato de Logging

**Problema:** Como registrar interações de forma estruturada, auditável e eficiente?

**Contexto e restrições:**
- Campos obrigatórios: `pergunta`, `empresa`, `documentos_recuperados`, `latencia_ms`, `custo_estimado_USD`
- Legível por humanos e processável por ferramentas

**Opções consideradas:**

| Formato | Trade-off |
|---|---|
| JSON Lines (.jsonl), append-only | Simples, streamável, grep-friendly, zero dependências |
| SQLite | Consultável via SQL, overhead de setup |
| CSV | Simples, mas perde estrutura em campos aninhados (listas) |

**Decisão:** JSON Lines (`.jsonl`), um objeto por linha, arquivo diário em `logs/YYYY-MM-DD.jsonl`.

**Exemplo de registro:**
```json
{
  "timestamp": "2026-06-08T14:32:01.123456+00:00",
  "empresa": "nortverde",
  "pergunta": "Quantos dias de férias tenho direito?",
  "resposta": "Segundo o Manual_RH_NorteVerde.pdf...",
  "documentos_recuperados": ["Manual_RH_NorteVerde.pdf"],
  "latencia_ms": 2340,
  "custo_estimado_USD": 0.002156,
  "tokens_input": 1230,
  "tokens_output": 298
}
```

**Consequências aceitas:**
- Ganha: zero dependências extras, fácil de inspecionar e exportar
- Abre mão: sem indexação para queries analíticas — volume não justifica banco