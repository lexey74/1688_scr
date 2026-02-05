from __future__ import annotations

from .deepl import translate_texts


def translate(texts: list[str], api_key: str | None, api_url: str, timeout: int) -> list[str]:
    if not texts:
        return []
    if not api_key:
        return texts
    return translate_texts(texts, api_key=api_key, api_url=api_url, timeout=timeout)
