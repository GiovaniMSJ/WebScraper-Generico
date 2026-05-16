from __future__ import annotations

import sys

from src.urls import collect_urls
from src.scraper import scrape_urls
from src.parser import build_arg_parser
from src.output import save_results, print_summary


def main() -> int:
    # Ponto de entrada do projeto: le argumentos, coleta URLs, executa o scraper
    # e decide se salva ou apenas imprime o resumo.
    parser = build_arg_parser()
    args = parser.parse_args()

    try:
        # As URLs podem vir por argumento, por --urls, por arquivo ou por input.
        urls = collect_urls(args)
    except (OSError, ValueError) as error:
        print(f"Erro ao ler URLs: {error}", file=sys.stderr)
        return 2

    if not urls:
        print("Nenhuma URL valida fornecida.", file=sys.stderr)
        return 2

    # Evita criar mais threads do que a quantidade real de URLs recebidas.
    workers = max(1, min(args.workers, len(urls)))

    print("Web Scraper generico")
    print(f"Total de URLs recebidas: {len(urls)}")

    # O scraping em si fica isolado em src/scraper.py.
    results = scrape_urls(urls, workers=workers, timeout=args.timeout)
    output_path = None if args.no_save else args.output

    if output_path:
        save_results(results, output_path)

    print_summary(results, output_path)
    return 0 if any(result.ok for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
