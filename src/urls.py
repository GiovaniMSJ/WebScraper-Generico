from __future__ import annotations

import argparse
import re
from typing import Iterable, List
from urllib.parse import urlparse


def normalize_url(url: str) -> str:
    # Aceita "site.com" e transforma em "https://site.com".
    url = url.strip()
    if not url:
        return ""

    parsed = urlparse(url)
    if not parsed.scheme:
        url = f"https://{url}"
        parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"URL invalida: {url}")

    return url


def parse_urls(values: Iterable[str]) -> List[str]:
    # Permite separar URLs por linha, virgula ou ponto e virgula.
    urls: List[str] = []

    for value in values:
        for item in re.split(r"[\n,;]+", value):
            item = item.strip()
            if not item:
                continue
            urls.append(normalize_url(item))

    # Remove duplicadas mantendo a ordem original.
    return list(dict.fromkeys(urls))


def load_urls_from_file(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8") as file:
        return parse_urls(file.readlines())



def collect_urls(args: argparse.Namespace) -> List[str]:
    # Junta todas as formas de entrada aceitas pelo CLI.
    raw_values: List[str] = []

    if args.urls:
        raw_values.extend(args.urls)
    if args.urls_text:
        raw_values.append(args.urls_text)

    urls = parse_urls(raw_values)

    if args.file:
        urls.extend(load_urls_from_file(args.file))

    urls = list(dict.fromkeys(urls))
    if urls:
        return urls

    typed_urls = input("Informe as URLs separadas por virgula ou linha: ").strip()
    return parse_urls([typed_urls])

