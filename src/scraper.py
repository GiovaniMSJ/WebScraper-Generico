from __future__ import annotations

import concurrent.futures
from typing import List

from src.config import DEFAULT_TIMEOUT
from src.models import ScrapeResult
from src.parser import extract_content
from src.text_processor import TextProcessor


def scrape_url(url: str, timeout: int = DEFAULT_TIMEOUT) -> ScrapeResult:
    # Import local: permite abrir --help e outras partes do projeto mesmo se
    # o Playwright ainda nao estiver instalado no ambiente.
    try:
        from playwright.sync_api import Error as PlaywrightError
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
        from playwright.sync_api import sync_playwright
    except ImportError:
        return ScrapeResult(
            url=url,
            ok=False,
            error=(
                "Playwright nao esta instalado. Rode: "
                "pip install -r requirements.txt && playwright install chromium"
            ),
        )

    try:
        with sync_playwright() as playwright:
            # Headless=True abre o Chromium sem interface grafica.
            browser = playwright.chromium.launch(headless=True)
            context = None

            try:
                # Contexto parecido com um navegador real, com locale e user-agent.
                context = browser.new_context(
                    ignore_https_errors=True,
                    locale="pt-BR",
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/124.0 Safari/537.36"
                    ),
                )
                page = context.new_page()
                page.set_default_timeout(timeout * 1000)

                # domcontentloaded costuma ser mais rapido que esperar tudo,
                # mas ainda deixa a pagina minimamente pronta para extracao.
                response = page.goto(url, wait_until="domcontentloaded", timeout=timeout * 1000)
                status_code = response.status if response else None
                content_type = response.headers.get("content-type", "") if response else ""

                try:
                    # Tenta esperar requisicoes terminarem; se a pagina nunca ficar
                    # ociosa, seguimos com o HTML que ja foi carregado.
                    page.wait_for_load_state("networkidle", timeout=5000)
                except PlaywrightTimeoutError:
                    pass

                if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
                    return ScrapeResult(
                        url=url,
                        ok=False,
                        status_code=status_code,
                        error=f"Conteudo nao HTML: {content_type or 'desconhecido'}",
                    )

                # page.content() pega o HTML depois da renderizacao inicial.
                html = page.content()
            finally:
                # Fecha recursos do navegador mesmo quando a URL falha.
                if context:
                    context.close()
                browser.close()

    except (PlaywrightTimeoutError, PlaywrightError, OSError) as error:
        return ScrapeResult(url=url, ok=False, error=str(error))

    content = extract_content(html)
    processor = TextProcessor()
    text = content["text"]

    if not text:
        return ScrapeResult(
            url=url,
            ok=False,
            status_code=status_code,
            title=content["title"],
            error="Nenhum texto encontrado na pagina",
        )

    return ScrapeResult(
        url=url,
        ok=True,
        status_code=status_code,
        title=content["title"],
        text=text,
        chunks=processor.chunk_text(text),
    )


def scrape_urls(urls: List[str], workers: int, timeout: int) -> List[ScrapeResult]:
    # Processa varias URLs em paralelo. Para sites sensiveis, reduza --workers.
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(scrape_url, url, timeout) for url in urls]
        return [future.result() for future in concurrent.futures.as_completed(futures)]
