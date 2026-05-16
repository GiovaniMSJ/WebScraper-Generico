from __future__ import annotations

import json
from dataclasses import asdict
from typing import List, Optional
from src.models import ScrapeResult


def save_results(results: List[ScrapeResult], output_path: str) -> None:
    # Transforma os dataclasses em dicionarios para salvar em JSON legivel.
    payload = {
        "scraped_count": sum(1 for result in results if result.ok),
        "error_count": sum(1 for result in results if not result.ok),
        "results": [asdict(result) for result in results],
    }

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)


def print_summary(results: List[ScrapeResult], output_path: Optional[str]) -> None:
    # Resumo simples para o usuario ver rapidamente o que deu certo ou errado.
    success_count = sum(1 for result in results if result.ok)
    error_count = len(results) - success_count

    print("=" * 80)
    print(f"URLs processadas: {len(results)}")
    print(f"Sucessos: {success_count}")
    print(f"Erros: {error_count}")

    for result in results:
        status = "OK" if result.ok else "ERRO"
        title = f" - {result.title}" if result.title else ""
        print(f"[{status}] {result.url}{title}")
        if result.error:
            print(f"      {result.error}")

    if output_path:
        print(f"Resultado salvo em: {output_path}")
