import json
from datetime import datetime, timezone
from pathlib import Path
from .config import LOGS_DIR


def log_interaction(
    tenant_id: str,
    question: str,
    result: dict,
    logs_dir: Path = LOGS_DIR,
) -> None:
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / f"{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.jsonl"

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "empresa": tenant_id,
        "pergunta": question,
        "resposta": result["resposta"],
        "documentos_recuperados": result["documentos_recuperados"],
        "latencia_ms": result["latencia_ms"],
        "custo_estimado_USD": result["custo_estimado_USD"],
        "tokens_input": result.get("tokens_input"),
        "tokens_output": result.get("tokens_output"),
    }

    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")