from dalalstreetdaily.dedupe import dedupe_items
from dalalstreetdaily.sample_data import SAMPLE_SOURCE_ITEMS


def test_dedupe_keeps_unique_sample_items() -> None:
    assert len(dedupe_items(SAMPLE_SOURCE_ITEMS)) == len(SAMPLE_SOURCE_ITEMS)


def test_dedupe_removes_same_url() -> None:
    items = [SAMPLE_SOURCE_ITEMS[0], SAMPLE_SOURCE_ITEMS[0].model_copy()]
    assert len(dedupe_items(items)) == 1
