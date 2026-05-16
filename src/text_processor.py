from __future__ import annotations

from typing import List
import re


class TextProcessor:
    """Limpa o texto extraido e divide em partes menores."""

    def __init__(self, chunk_size: int = 2000, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def clean_text(self, text: str) -> str:
        if not text:
            return ""

        # Normaliza espacos e remove caracteres invisiveis/de controle.
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", text)
        return text.strip()

    def chunk_text(self, text: str) -> List[str]:
        text = self.clean_text(text)
        if not text:
            return []

        if len(text) <= self.chunk_size:
            return [text]

        chunks: List[str] = []
        start = 0

        while start < len(text):
            end = min(start + self.chunk_size, len(text))

            if end < len(text):
                # Procura um ponto natural de quebra para nao cortar frases no meio.
                for separator in [". ", "\n\n", "\n", " "]:
                    last_separator = text.rfind(
                        separator,
                        start + self.chunk_size // 2,
                        end,
                    )
                    if last_separator > start:
                        end = last_separator + len(separator)
                        break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # Mantem uma pequena sobreposicao para nao perder contexto entre chunks.
            next_start = end - self.overlap
            if next_start <= start:
                next_start = start + self.chunk_size // 2
            start = next_start

            # Protecao simples contra paginas enormes ou loops inesperados.
            if len(chunks) > 1000:
                break

        return chunks

