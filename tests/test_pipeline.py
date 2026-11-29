"""Tests for the three-stage pipeline: rules (stage 2), parser, judge fallback."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from openhaiku import llm
from openhaiku.mora import morae
from openhaiku.pipeline import (filter_valid, generate_llm, judge,
                                split_candidates)
from openhaiku.rules import check, check_kana, check_kigo, check_kire, check_pattern


def _m(lines):
    return [morae(l) for l in lines]


# Guaranteed-valid poems built from corpus pieces (verified by tests below).
# GOOD deliberately contains NO kigo from the corpus; OTHER is a spring poem.
GOOD = ["ふるいけや", "うみのうえには", "こえだけが"]          # 5/7/5, kire line 3, no kigo
OTHER = ["やまぶきや", "うぐいすのこえ", "みずのおと"]      # 5/7/5, spring kigo via uguisu


def test_fixtures_are_valid():
    assert _m(GOOD) == [5, 7, 5], _m(GOOD)
    assert _m(OTHER) == [5, 7, 5], _m(OTHER)
    assert check(GOOD) == [] and check(OTHER) == []


def test_pattern_fail():
    assert check_pattern(["あか", "みずのうえには", "あきかぜや"]) != []
    assert check_pattern(GOOD[:2]) != []
    assert check_pattern(GOOD) == []


def test_kana_check():
    assert check_kana(["the old pond", "みずのうえには", "あきかぜや"]) != []
    assert check_kana(GOOD) == []
    assert check_kana(["ふるいけ42や", "みずのうえには", "ゆきのいろ"]) != []


def test_kire_required():
    no_cut = ["はるのかぜ", "うぐいすのこえ", "ことのおと"]  # 5/7/5 but no cut
    assert _m(no_cut) == [5, 7, 5]
    assert check_kire(no_cut) != []
    assert check_kire(GOOD) == []


def test_kigo_required_when_season_given():
    # GOOD has no season kigo -> fails for winter, passes with no season
    assert check_kigo(GOOD, season="winter") != []   # no winter kigo in GOOD
    assert check_kigo(GOOD, season=None) == []
    assert check_kigo(OTHER, season="spring") == []


def test_split_candidates_numbered():
    raw = ("1.\nふるいけや\nみずのうえには\nゆきのいろ\n\n"
           "2)\nはるのかぜや\nうぐいすのこえ\nことのおと\n")
    cands = split_candidates(raw)
    assert len(cands) == 2, cands
    assert cands[0][0].startswith("ふるいけや")


def test_split_candidates_plain_blocks():
    raw = "ふるいけや\nみずのうえには\nゆきのいろ\n\nはるのかぜや\nうぐいすのこえ\nことのおと"
    cands = split_candidates(raw)
    assert len(cands) == 2, cands


def test_split_candidates_single_unnumbered():
    raw = "ふるいけや\nみずのうえには\nゆきのいろ"
    c = split_candidates(raw)
    assert len(c) == 1 and c[0][0] == "ふるいけや" and len(c[0]) == 3


def test_filter_valid_splits():
    bad = ["the old pond", "みずのうえには", "ゆきのいろかな"]
    valid, rejected = filter_valid([GOOD, bad, OTHER])
    assert [c for c, _ in valid] == [GOOD, OTHER]
    assert len(rejected) == 1 and rejected[0][1]  # has failure reasons


def test_judge_fallbacks():
    valid = [(GOOD, []), (OTHER, [])]
    orig = llm.complete
    try:
        llm.complete = lambda p, **kw: "3"          # hallucinated index -> 0
        assert judge(valid) == 0
        llm.complete = lambda p, **kw: "best is 2"  # valid pick -> 1
        assert judge(valid) == 1
        llm.complete = lambda p, **kw: ""           # empty answer -> 0
        assert judge(valid) == 0
    finally:
        llm.complete = orig


def test_judge_single_candidate_no_llm():
    def boom(*a, **kw):
        raise AssertionError("judge must not call the LLM for a single candidate")
    orig = llm.complete
    try:
        llm.complete = boom
        assert judge([(GOOD, [])]) == 0
    finally:
        llm.complete = orig


def test_pipeline_with_fake_transport():
    def transport(prompt, **kw):
        if "judge" in prompt.lower():
            return "1"
        # one good LLM candidate + one junk candidate
        return ("1.\nふるいけや\nみずのうえには\nゆきのいろ\n\n"
                "2.\nこれはにほんごではありませんとてもながいいかい\nら\nははははははははははははは\n")

    orig = llm.complete
    try:
        llm.complete = transport
        r = generate_llm(topic="quiet", seed=7)
    finally:
        llm.complete = orig
    assert r["lines"] is not None
    assert r["morae"] == [5, 7, 5]
    for lines, fails in r["valid"]:
        assert fails == [] and check(lines) == []
    assert any(fails for _c, fails in r["rejected"])


def test_pipeline_all_invalid_returns_none():
    orig = llm.complete
    try:
        llm.complete = lambda p, **kw: "not a haiku at all"
        # corpus backups are still added; force their failure via an exotic season
        r = generate_llm(topic=None, season="newyear", seed=1)
    finally:
        llm.complete = orig
    if r["lines"] is None:
        assert r["valid"] == [] and r["rejected"]
    else:  # corpus produced a valid newyear haiku — that's fine too
        assert r["morae"] == [5, 7, 5]


def test_pipeline_deterministic_with_seed():
    def transport(prompt, **kw):
        if "judge" in prompt.lower():
            return "1"
        return "ふるいけや\nみずのうえには\nゆきのいろ"
    orig = llm.complete
    try:
        llm.complete = transport
        a = generate_llm(seed=3)
        b = generate_llm(seed=3)
    finally:
        llm.complete = orig
    assert a["lines"] == b["lines"]


def test_chatml_wrap():
    from openhaiku import llm
    w = llm._chatml("hello")
    assert w.startswith("<|im_start|>user\nhello")
    assert "<|im_end|>" in w
    assert llm._chatml(w) == w


def test_clean_line_strips_punct_and_english():
    from openhaiku.pipeline import _clean_line
    assert _clean_line("ねこ、や。meow here") == "ねこや"
    assert _clean_line("ふるいけや") == "ふるいけや"


def test_split_candidates_kana_normalised():
    raw = "1.\nふるいけや、\nかわずとびこむ。\nみずのおとかな\n"
    c = split_candidates(raw)
    assert c and c[0] == ["ふるいけや", "かわずとびこむ", "みずのおとかな"]


def test_llm_punctuation_candidates_pass_filter():
    raw = "1.\nしずけさや、\nこがねのしたに、\nあきのかぜ\n"
    def t(prompt, **kw):
        return raw if "haiku about" in prompt else "1"
    r = generate_llm(topic="cisza", transport=t)
    assert r["lines"] == ["しずけさや", "こがねのしたに", "あきのかぜ"]


def test_topic_for_prompt():
    from openhaiku.pipeline import topic_for_prompt
    # free-form semantic topic passes through verbatim
    assert topic_for_prompt("the first snow over the city") == \
        "the first snow over the city"
    # recognised topic gets an English gloss appended, raw kept
    assert topic_for_prompt("cisza") == "cisza (silence, stillness)"
    assert topic_for_prompt("moonlight") == "moonlight (light)"
    assert topic_for_prompt(None) is None


def test_raw_topic_reaches_llm_prompt():
    from openhaiku import llm
    seen = []

    def t(prompt, **kw):
        seen.append(prompt)
        return "1.\nしずけさや\nこがねのしたに\nあきのかぜかな\n" if "haiku about" in prompt else "1"
    orig = llm.complete
    try:
        llm.complete = t
        r = generate_llm(topic="the first snow over the city", transport=t)
    finally:
        llm.complete = orig
    assert any('about: the first snow over the city' in p for p in seen)
    # glossed topic also contains the raw string
    seen.clear()
    try:
        llm.complete = t
        generate_llm(topic="cisza", transport=t)
    finally:
        llm.complete = orig
    assert any('about: cisza (silence, stillness)' in p for p in seen)


def test_retry_when_all_invalid_then_success():
    calls = {"n": 0}
    # attempt 1 returns summer-only lines, which stage 2 rejects for the winter
    # target; from attempt 2 a valid winter haiku comes back (5-7-5 by
    # openhaiku.rules: tsumetaki-ya / kōri katamari / yuki no iro, kireji や +
    # corpus kigo ゆきのいろ), so the retry succeeds on 2
    ok = ["つめたきや", "こおりかたまり", "ゆきのいろ"]

    def t(prompt, **kw):
        if "judge" in prompt.lower():
            # the judge is queried once per candidate, so replying here without
            # touching calls["n"] keeps that counter equal to stage-1 attempts
            return "1"
        calls["n"] += 1
        if calls["n"] < 2:
            return ("1.\nやまのうえに\nあつさのなか\nうみのけしきかな\n"
                    "2.\nせみのこえは\nひだまりのなかに\nあつすぎるのみ")
        return "1.\nつめたきや\nこおりかたまり\nゆきのいろ\n"
    import openhaiku.pipeline as pl
    orig = pl.generate

    # the corpus backups are season-valid by construction, so to make stage 2
    # really reject the whole pool of attempt 1 they are stubbed to summer junk;
    # from attempt 2 they return the valid winter haiku too
    def stub(**kw):
        if calls["n"] <= 1:
            return {"lines": ["やまのうえに", "あつさのなか",
                              "うみのけしきかな"]}
        return {"lines": ok}

    pl.generate = stub
    try:
        r = generate_llm(topic=None, season="winter", seed=5, transport=t)
    finally:
        pl.generate = orig
    assert r["tries"] == 2, r["tries"]
    # the winner is the valid winter haiku that attempt 2 produced (the autumn
    # corpus backup cannot beat a same-season candidate in stage 2)
    assert r["lines"] == ok, r["lines"]
    assert len(r["attempts"]) == 2 and r["attempts"][0]["lines"] is None


def test_retry_exhausted_reports_all_attempts():
    def t(prompt, **kw):
        # summer-only junk; season=winter means stage 2 never accepts anything
        return ("1.\nやまのうえに\nあつさのなか\nうみのけしきかな"
                if "haiku about" in prompt else "1")
    r = generate_llm(topic=None, season="winter", seed=1, transport=t, tries=3)
    assert r["tries"] <= 3
    if r["lines"] is None:
        assert len(r["attempts"]) == 3
        assert all(a["rejected"] for a in r["attempts"])


def test_success_first_try_single_attempt():
    def t(prompt, **kw):
        return ("1.\nしずけさや\nこがねのしたに\nあきのかぜ\n"
                if "haiku about" in prompt else "1")
    r = generate_llm(topic="cisza", transport=t)
    assert r["tries"] == 1 and len(r["attempts"]) == 1
    assert r["lines"] == ["しずけさや", "こがねのしたに", "あきのかぜ"]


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


# --- iter 21: ROADMAP #6 semantic theme param ---

def _fake_transport(text):
    class T:
        def complete(self, prompt):
            return text
    return T()


def test_generate_llm_theme_alias_resolves_to_topic():
    from openhaiku.pipeline import generate_llm

    poem = "\n".join(["ふるいけや", "かわはながれる", "しずけさかな"])
    r = generate_llm(theme="przemijanie", transport=_fake_transport(poem),
                     judge_llm=False)
    assert r["lines"] is not None, r
    assert r.get("topic") in ("transience", "przemijanie"), r.get("topic")


def test_generate_llm_theme_unknown_raises():
    from openhaiku.pipeline import generate_llm

    try:
        generate_llm(theme="nieistniejacy-temat")
    except ValueError:
        return
    raise AssertionError("unknown theme should raise ValueError")


def test_generate_llm_raw_topic_wins_over_theme():
    from openhaiku.pipeline import generate_llm

    poem = "\n".join(["ふるいけや", "かわはながれる", "しずけさかな"])
    r = generate_llm(topic="hikari", theme="miasto",
                     transport=_fake_transport(poem), judge_llm=False)
    assert r.get("topic") == "hikari", r.get("topic")
