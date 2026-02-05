from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from datetime import datetime

from src.scrape import Offer


def _line_for_offer(offer: Offer, description_en: str) -> str:
    rating = f"{offer.seller_score:.1f}"
    if offer.seller_signals:
        rating = f"{rating} ({offer.seller_signals})"
    price = offer.price_text or "N/A"
    description = description_en or offer.title_cn or "N/A"
    return f"- URL: {offer.url} | Description: {description} | Price: {price} | Rating: {rating}"


def write_markdown(
    output_dir: Path,
    filename_prefix: str,
    cheapest: list[Offer],
    top_rated: list[Offer],
    translations: dict[str, str],
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = output_dir / f"{filename_prefix}_{timestamp}.md"

    lines = ["# Cheapest 10"]
    for offer in cheapest:
        description_en = translations.get(offer.url, "")
        lines.append(_line_for_offer(offer, description_en))

    lines.append("")
    lines.append("# Best Seller Rating 10")
    for offer in top_rated:
        description_en = translations.get(offer.url, "")
        lines.append(_line_for_offer(offer, description_en))

    file_path.write_text("\n".join(lines), encoding="utf-8")
    return file_path
