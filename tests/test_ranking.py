from datetime import date

from dalalstreetdaily.ranking import rank_notes
from dalalstreetdaily.sample_data import sample_notes


def test_rank_notes_scores_and_orders() -> None:
    notes = rank_notes(sample_notes(), date(2026, 4, 29))
    assert notes[0].importance_score >= notes[-1].importance_score
    assert all(note.confidence >= 0.6 for note in notes)


def test_sanity_flags_target_price_ratio() -> None:
    note = sample_notes()[0]
    note.target_price = 10000
    note.cmp = 100
    ranked = rank_notes([note], date(2026, 4, 29))
    assert "target_price_outside_0.3x_to_3x_cmp" in ranked[0].sanity_flags
