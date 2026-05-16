from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class ScrapeResult:
    """Resultado padronizado de uma tentativa de scraping."""

    url: str
    ok: bool
    status_code: Optional[int] = None
    title: str = ""
    text: str = ""
    chunks: Optional[List[str]] = None
    error: Optional[str] = None
