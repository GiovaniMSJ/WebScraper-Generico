from __future__ import annotations

import argparse
from html.parser import HTMLParser
from typing import List, Optional

from src.config import DEFAULT_OUTPUT, DEFAULT_TIMEOUT, DEFAULT_WORKERS
from src.text_processor import TextProcessor


class PageTextParser(HTMLParser):
    """Extrai titulo e texto visivel de uma pagina HTML."""

    # Tags ignoradas porque normalmente nao carregam conteudo principal.
    SKIP_TAGS = {"script", "style", "noscript", "svg", "nav", "footer", "header"}

    # Tags que indicam quebra de bloco no texto extraido.
    BLOCK_TAGS = {
        "address",
        "article",
        "aside",
        "blockquote",
        "br",
        "div",
        "figcaption",
        "figure",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "li",
        "main",
        "p",
        "section",
        "table",
        "td",
        "th",
        "tr",
        "ul",
        "ol",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        # _skip_depth permite ignorar tambem o conteudo dentro de tags aninhadas.
        self._skip_depth = 0
        self._in_title = False
        self._title_parts: List[str] = []
        self._text_parts: List[str] = []

    @property
    def title(self) -> str:
        return " ".join(" ".join(self._title_parts).split())

    @property
    def text(self) -> str:
        return "\n".join(part for part in self._text_parts if part.strip())

    def handle_starttag(self, tag: str, attrs: List[tuple[str, Optional[str]]]) -> None:
        tag = tag.lower()
        if tag in self.SKIP_TAGS:
            self._skip_depth += 1
            return

        if tag == "title":
            self._in_title = True
            return

        if self._skip_depth == 0 and tag in self.BLOCK_TAGS:
            self._append_break()

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in self.SKIP_TAGS and self._skip_depth:
            self._skip_depth -= 1
            return

        if tag == "title":
            self._in_title = False
            return

        if self._skip_depth == 0 and tag in self.BLOCK_TAGS:
            self._append_break()

    def handle_data(self, data: str) -> None:
        # HTMLParser chama este metodo para cada pedaco de texto encontrado.
        value = " ".join(data.split())
        if not value:
            return

        if self._in_title:
            self._title_parts.append(value)
            return

        if self._skip_depth == 0:
            self._text_parts.append(value)

    def _append_break(self) -> None:
        if self._text_parts and self._text_parts[-1] != "\n":
            self._text_parts.append("\n")


def extract_content(html: str) -> dict[str, str]:
    # Converte HTML bruto/renderizado em dados simples usados pelo scraper.
    parser = PageTextParser()
    parser.feed(html)
    parser.close()

    processor = TextProcessor()
    return {
        "title": processor.clean_text(parser.title),
        "text": processor.clean_text(parser.text),
    }


def build_arg_parser() -> argparse.ArgumentParser:
    # Define a interface de linha de comando usada pelo main.py.
    parser = argparse.ArgumentParser(description="Scraper generico de paginas web.")
    parser.add_argument("urls", nargs="*", help="URLs para realizar scraping.")
    parser.add_argument("--urls", dest="urls_text", help="URLs separadas por virgula ou linha.")
    parser.add_argument("--file", help="Arquivo .txt com uma URL por linha.")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="Arquivo JSON de saida.")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="Timeout por URL.")
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS, help="Quantidade de threads.")
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Nao salva JSON; apenas exibe o resumo no terminal.",
    )
    return parser
