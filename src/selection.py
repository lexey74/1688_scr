from __future__ import annotations

import math
from typing import Iterable

from src.scrape import Offer


def select_cheapest(offers: list[Offer], limit: int = 10) -> list[Offer]:
    priced = [o for o in offers if o.price_min is not None]
    priced.sort(key=lambda o: (o.price_min, -o.seller_score, o.url))
    return priced[:limit]


def select_top_rated(offers: list[Offer], limit: int = 10) -> list[Offer]:
    def rating_key(o: Offer):
        price = o.price_min if o.price_min is not None else math.inf
        return (o.seller_score, -price)

    return sorted(offers, key=rating_key, reverse=True)[:limit]
