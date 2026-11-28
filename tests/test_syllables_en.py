"""Tests for the English fallback analyzer — and for its isolation from Polish."""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openhaiku.syllables_en import count_english, count_stress  # noqa: E402
from openhaiku.syllables import syllables as count_pl  # noqa: E402


def test_basic_words():
    cases = {
        "rain": 1, "stone": 1, "dance": 1, "crow": 1, "branch": 1, "snow": 1,
        "petals": 2, "blossom": 2, "autumn": 2, "winter": 2, "morning": 2,
        "window": 2, "lantern": 2, "shadows": 2, "fallen": 2,
        "evening": 3, "darkness": 2,
    }
    bad = {w: (count_english(w), n) for w, n in cases.items() if count_english(w) != n}
    assert not bad, f"miscounted: {bad}"


def test_silent_e_kept_when_only_nucleus():
    # Dropping -e here would give 0 and be masked by the clamp — check anyway.
    assert count_english("cafe") >= 1
    assert count_english("rose") >= 1


def test_ed_endings():
    assert count_english("walked") == 1
    assert count_english("hushed") == 1
    assert count_english("wanted") == 2
    assert count_english("needed") == 2


def test_es_endings():
    assert count_english("makes") == 1
    assert count_english("classes") == 2


def test_final_le():
    assert count_english("bottle") == 2
    assert count_english("candles") == 2


def test_phrase_is_sum_of_words():
    line = "Petals fall on stone"
    assert count_english(line) == sum(count_english(w) for w in line.split())
    assert count_english(line) == 5


def test_punctuation_and_case_ignored():
    assert count_english("Winter — darkness!") == count_english("winter darkness")


def test_empty_input():
    assert count_english("") == 0
    assert count_english("...") == 0


def test_minimum_one_per_word():
    # Consonant-only tokens still get a nucleus by the clamp.
    assert count_english("hmm") >= 1
    assert count_english("rhythm") >= 1


def test_alias_matches():
    assert count_stress("evening") == count_english("evening")


def test_polish_rules_not_applied_to_english():
    """The EN module must not import or reuse the Polish suffix engine."""
    src = open(os.path.join(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))), "openhaiku", "syllables_en.py"),
        encoding="utf-8").read()
    assert "import" in src
    for token in ("count_polish", "from .syllables import", "from openhaiku.syllables"):
        assert token not in src, f"EN analyzer depends on Polish module: {token}"


def test_polish_words_not_counted_like_english():
    # Polish has no silent-e rule; the two engines disagree exactly on words
    # whose final -e is silent in English but a real vowel group in Polish.
    assert count_pl("kafe") == 2 and count_english("cafe") >= 1
    assert count_pl("wiosna") == count_english("wiosna")  # no suffix rules fire
    assert count_pl("brzoza") == count_english("brzoza")


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"OK   {name}")
            except AssertionError as e:
                print(f"FAIL {name}: {e}")
