from __future__ import annotations

from collections.abc import Iterable

from dalalstreetdaily.fetcher import canonical_url
from dalalstreetdaily.models import SourceItem

AUTHORITY = {
    "brokerage": 5,
    "Moneycontrol": 4,
    "Economic": 3,
    "BQ": 2,
    "CNBC-TV18": 2,
}


def shingles(text: str, size: int = 5) -> set[str]:
    tokens = text.lower().split()[:500]
    if len(tokens) <= size:
        return {" ".join(tokens)}
    return {" ".join(tokens[index : index + size]) for index in range(len(tokens) - size + 1)}


def jaccard(left: set[str], right: set[str]) -> float:
    if not left or not right:
        return 0
    return len(left & right) / len(left | right)


def authority_score(item: SourceItem) -> int:
    for key, score in AUTHORITY.items():
        if (
            key.lower() in item.source_publication.lower()
            or key.lower() in item.source_name.lower()
        ):
            return score
    return 1


def dedupe_items(items: Iterable[SourceItem], threshold: float = 0.85) -> list[SourceItem]:
    by_url: dict[str, SourceItem] = {}
    for item in items:
        key = canonical_url(str(item.url))
        current = by_url.get(key)
        if current is None or authority_score(item) > authority_score(current):
            by_url[key] = item

    kept: list[SourceItem] = []
    kept_shingles: list[set[str]] = []
    for item in sorted(by_url.values(), key=authority_score, reverse=True):
        item_shingles = shingles(item.text)
        duplicate_index = next(
            (
                index
                for index, existing in enumerate(kept_shingles)
                if jaccard(item_shingles, existing) >= threshold
            ),
            None,
        )
        if duplicate_index is None:
            kept.append(item)
            kept_shingles.append(item_shingles)
        elif authority_score(item) > authority_score(kept[duplicate_index]):
            kept[duplicate_index] = item
            kept_shingles[duplicate_index] = item_shingles
    return kept
