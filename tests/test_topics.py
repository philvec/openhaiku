"""Tests for semantic topic resolution (ROADMAP #10: topic given semantically)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from openhaiku.corpus_ja import TOPICS, resolve_topic, topic_phrase_set


def test_raw_key_still_works():
    assert resolve_topic("hikari") == "hikari"
    assert topic_phrase_set("quiet") == TOPICS["quiet"]


def test_synonyms_resolve():
    assert resolve_topic("Silence") == "quiet"
    assert resolve_topic("MOONLIGHT") == "hikari"
    assert resolve_topic("  path ") == "michi"
    assert topic_phrase_set("noise") == TOPICS["sound"]
    assert topic_phrase_set("światło") == TOPICS["hikari"]


def test_extra_synonyms_resolve():
    # Polish + extra English synonyms added in iter 15 (ROADMAP #10)
    assert resolve_topic("cisza") == "quiet"
    assert resolve_topic("spokój") == "quiet"
    assert resolve_topic("blask") == "hikari"
    assert resolve_topic("księżyc") == "hikari"
    assert resolve_topic("szlak") == "michi"
    assert resolve_topic("trail") == "michi"
    assert resolve_topic("głos") == "sound"
    assert topic_phrase_set("spokoj") == TOPICS["quiet"]


def test_unknown_topic_is_none():
    assert resolve_topic("existential dread") is None
    assert topic_phrase_set("existential dread") is None
    assert resolve_topic("") is None
    assert resolve_topic(None) is None


def test_synonyms_target_existing_topics():
    from openhaiku.corpus_ja import TOPIC_SYNONYMS
    for syn, target in TOPIC_SYNONYMS.items():
        assert target in TOPICS, f"{syn} -> unknown topic {target}"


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


# --- iter 20: ROADMAP #6 semantic theme pools + kana phrases ---

def test_new_theme_pools_exist():
    for key in ("transience", "city", "childhood"):
        assert key in TOPICS, key
        assert len(TOPICS[key]) >= 8, key


def test_mora_count_of_new_pools():
    from openhaiku.mora import morae
    for key in ("transience", "city", "childhood"):
        for w in TOPICS[key]:
            assert 1 <= len(morae(w)) <= 4, (key, w)


def test_new_aliases_resolve():
    from openhaiku.corpus_ja import TOPIC_SYNONYMS
    for syn in ("przemijanie", "miasto", "dziecko", "urban", "childhood"):
        assert syn in TOPIC_SYNONYMS, syn
        assert resolve_topic(syn) in TOPICS, syn


def test_kana_in_new_phrases():
    # new phrases must be kana (romaji would never match a generated haiku)
    import re
    for key in ("transience", "city", "childhood"):
        for w in TOPICS[key]:
            assert re.search(r"[\u3040-\u30ff]", w), (key, w)
