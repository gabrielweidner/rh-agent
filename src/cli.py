import argparse
from dotenv import load_dotenv
from .config import TENANTS
from .ingestor import ingest_tenant
from .agent import answer
from .logger import log_interaction

load_dotenv()


def cmd_ingest(args):
    tenants = [args.tenant] if args.tenant else list(TENANTS.keys())
    for tenant_id in tenants:
        print(f"\nIngerindo: {TENANTS[tenant_id]}")
        count = ingest_tenant(tenant_id)
        print(f"  Total: {count} chunks indexados")


def cmd_query(args):
    result = answer(args.tenant, args.question)
    print(f"\n{result['resposta']}")
    if result["documentos_recuperados"]:
        print(f"\nFontes: {', '.join(result['documentos_recuperados'])}")
    print(f"Latência: {result['latencia_ms']}ms | Custo: ${result['custo_estimado_USD']:.6f}")
    log_interaction(args.tenant, args.question, result)


def main():
    parser = argparse.ArgumentParser(description="Agente de RH multi-tenant")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ingest = sub.add_parser("ingest", help="Ingerir documentos no vector store")
    p_ingest.add_argument(
        "--tenant",
        choices=list(TENANTS.keys()),
        help="Ingerir apenas este tenant (padrão: todos)",
    )
    p_ingest.set_defaults(func=cmd_ingest)

    p_query = sub.add_parser("query", help="Fazer uma pergunta")
    p_query.add_argument("--tenant", required=True, choices=list(TENANTS.keys()))
    p_query.add_argument("question", help="Pergunta em português")
    p_query.set_defaults(func=cmd_query)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()