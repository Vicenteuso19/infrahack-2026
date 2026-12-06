"""python -m croma_infra [--live] {predio,norma,buscar,articulos} ..."""
import argparse
import json
import sys

from .client import CromaClient, CromaError
from .demo import demo_client


def main():
    parser = argparse.ArgumentParser(description="Croma aislado; sin red salvo --live")
    parser.add_argument("--live", action="store_true", help="Usa clave del entorno y consume créditos")
    subs = parser.add_subparsers(dest="command", required=True)
    predio = subs.add_parser("predio")
    predio.add_argument("comuna")
    predio.add_argument("rol")
    norma = subs.add_parser("norma")
    norma.add_argument("norm_id")
    norma.add_argument("--offset", type=int, default=0)
    norma.add_argument("--limit", type=int, default=20)
    buscar = subs.add_parser("buscar")
    buscar.add_argument("query")
    articulos = subs.add_parser("articulos")
    articulos.add_argument("query")
    articulos.add_argument("--norm-id")
    args = parser.parse_args()
    try:
        # No lee .env automáticamente: evita cargar secretos al ejecutar fixtures.
        client = CromaClient() if args.live else demo_client()
        if args.command == "predio":
            result = client.property(args.comuna, args.rol)
        elif args.command == "norma":
            result = client.norm(args.norm_id, offset=args.offset, limit=args.limit)
        elif args.command == "buscar":
            result = client.search_norms(args.query)
        else:
            result = client.search_articles(args.query, norm_id=args.norm_id)
    except (CromaError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
