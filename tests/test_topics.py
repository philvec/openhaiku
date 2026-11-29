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
