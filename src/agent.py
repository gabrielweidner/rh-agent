import time
import anthropic
from .config import TENANTS, ANTHROPIC_MODEL
from .retriever import retrieve

_SYSTEM = """Você é um assistente interno de RH da empresa {company_name}.
Responda as perguntas dos colaboradores com base EXCLUSIVAMENTE nos documentos fornecidos.
Cite o nome do arquivo entre parênteses ao usar uma informação específica, por exemplo: (Manual_RH.pdf).
Responda sempre em português.
Se a informação não estiver nos documentos, diga: "Não encontrei essa informação nos documentos disponíveis."

Documentos:
{context}"""


def answer(tenant_id: str, question: str, chroma_dir=None) -> dict:
    t0 = time.time()

    retrieve_kwargs = {"chroma_dir": chroma_dir} if chroma_dir is not None else {}
    chunks = retrieve(tenant_id, question, **retrieve_kwargs)

    context = "\n\n---\n\n".join(
        f"[{c['source_file']}]\n{c['text']}" for c in chunks
    )
    source_files = list(dict.fromkeys(c["source_file"] for c in chunks))
    company_name = TENANTS[tenant_id]

    client = anthropic.Anthropic()
    message = client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=1024,
        system=_SYSTEM.format(company_name=company_name, context=context),
        messages=[{"role": "user", "content": question}],
    )

    latency_ms = int((time.time() - t0) * 1000)
    input_tokens = message.usage.input_tokens
    output_tokens = message.usage.output_tokens

    return {
        "resposta": message.content[0].text,
        "documentos_recuperados": source_files,
        "latencia_ms": latency_ms,
        "tokens_input": input_tokens,
        "tokens_output": output_tokens,
        "custo_estimado_USD": round(
            (input_tokens * 0.0000008) + (output_tokens * 0.000004), 6
        ),
    }