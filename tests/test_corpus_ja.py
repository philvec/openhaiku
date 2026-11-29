"""Corpus integrity: every entry's mora count matches its line slot."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openhaiku.corpus_ja import (  # noqa: E402
    KIGO, PHRASES, KIREJI, SEASONS, kigo_by_season, phrases_for_role, all_entries,
)
from openhaiku.mora import morae  # noqa: E402

TARGET = {"s5": 5, "s6": 6, "m7": 7}


def test_kigo_mora_counts():
    bad = [(k, s, r, morae(k)) for (k, s, r) in KIGO if morae(k) != TARGET[r]]
    assert not bad, f"kigo with wrong mora count: {bad}"


def test_phrases_mora_counts():
    bad = [(p, r, morae(p)) for (p, r) in PHRASES if morae(p) != TARGET[r]]
    assert not bad, f"phrases with wrong mora count: {bad}"


def test_kigo_seasons_valid():
    bad = [k for k in KIGO if k[1] not in SEASONS]
    assert not bad, f"unknown season tag: {bad}"


def test_every_season_has_material():
    for s in ("spring", "summer", "autumn", "winter"):
        ks = kigo_by_season(s)
        assert any(r == "s5" for _, _, r in ks), f"{s}: no 5-mora kigo"
        assert any(r == "m7" for _, _, r in ks), f"{s}: no 7-mora kigo"


def test_phrases_for_role_consistent():
    for season in SEASONS:
        for role in ("s5", "m7"):
            got = phrases_for_role(role, season)
            assert all(m == TARGET[role] for _, _, m in got), (season, role, got)


def test_no_duplicate_entries():
    ents = list(all_entries())
    assert len(ents) == len(set(ents))


def test_kireji_present():
    cuts = {k for k, _ in KIREJI}
    assert {"や", "かな"} <= cuts


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"OK   {name}")
            except AssertionError as e:
                print(f"FAIL {name}: {e}")
