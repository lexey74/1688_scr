from __future__ import annotations

from typing import Iterable
import requests


def translate_texts(texts: list[str], api_key: str, api_url: str, timeout: int) -> list[str]:
    if not texts:
        return []

    data = {
        "auth_key": api_key,
        "text": texts,
        "target_lang": "EN",
    }
    resp = requests.post(api_url, data=data, timeout=timeout)
    resp.raise_for_status()
    payload = resp.json()
    translations = payload.get("translations", [])
    results = []
    for entry in translations:
        results.append(entry.get("text", ""))
    return results
