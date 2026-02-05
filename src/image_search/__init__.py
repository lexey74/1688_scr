from __future__ import annotations

from pathlib import Path

from .carmenliukang import CarmenLiukangImageSearch


class ImageSearchError(RuntimeError):
    pass


def get_search_url(provider: str, image_path: Path, repo_path: Path, timeout: int) -> str:
    provider_key = provider.strip().lower()
    if provider_key in {"carmenliukang", "image_search_products"}:
        return CarmenLiukangImageSearch(repo_path=repo_path).search(
            image_path=image_path, timeout=timeout
        )
    raise ImageSearchError(f"Unknown image search provider: {provider}")
