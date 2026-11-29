"""Tests for the deterministic stage-3 scorer (offline mode, --no-llm)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from openhaiku.pipeline import pick_best, score


def _valid(lines):
    return (lines, [])


def test_preferred_kireji_beats_plain():
    with_cut = ["しずけさや", "やまびこかえる", "こえのきえる"]
    plain = ["あきのかぜ", "まつばをわたる", "とりのなきごえ"]
    assert score(with_cut, season="autumn") > score(plain, season="autumn")


def test_kigo_counts_when_season_set():
    winter = ["ゆきのいろや", "こおりかたまりの", "したのみず"]
    no_kigo = ["とほいかぜや", "こおりかたまりの", "したのみず"]
    # 'ゆき' is a winter kigo, 'かぜ' alone is not one of winter
    assert score(winter, season="winter") >= score(no_kigo, season="winter") + 1


def test_season_none_ignores_kigo_bonus():
    a = ["ゆきのいろや", "こおりかたまりの", "したのみず"]
    b = ["とほいかぜや", "こおりかたまりの", "したのみず"]
    assert score(a) == score(b)


def test_pick_best_picks_max_first_wins_ties():
    weak = ["あきのかぜ", "まつばをわたる", "とりのなきごえ"]
    strong = ["しずけさや", "やまびこかえる", "こえのきえる"]
    valid = [_valid(weak), _valid(strong)]
    assert pick_best(valid, season="autumn") == 1
    ties = [_valid(weak), _valid(list(weak))]
    assert pick_best(ties, season="autumn") == 0


def test_score_deterministic_across_calls():
    lines = ["つめたきや", "こおりかたまり", "ゆきのいろ"]
    assert score(lines, season="winter") == score(lines, season="winter")


if __name__ == "__main__":
    import traceback
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"OK   {name}")
            except Exception:
                fails += 1
                print(f"FAIL {name}")
                traceback.print_exc()
    sys.exit(1 if fails else 0)
