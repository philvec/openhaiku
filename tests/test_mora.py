"""Validation of the Japanese mora counter against hand-checked readings."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openhaiku.mora import is_haiku, morae, pattern  # noqa: E402

CASES = [
    # basic: one mora per kana
    ("ねこ", 2),                 # ne-ko
    ("ふるいけ", 4),             # fu-ru-i-ke
    ("いかれかな", 5),
    # moraic nasal ん
    ("せんせい", 4),             # se-n-se-i
    ("ほん", 2),                 # ho-n
    ("秋", 0),                   # kanji ignored (no kana reading inline)
    ("あき", 2),
    # sokuon (geminate)
    ("がっこう", 4),             # ga-kk-o-u -> が・っ・こ・う
    ("キット", 3),               # キ・ッ・ト
    ("きっぷ", 3),               # き・っぷ
    # yōon: small ゃゅょ fuse with base
    ("きゃく", 2),               # kya-ku
    ("ひゃく", 2),               # hya-ku
    ("ちゃわん", 3),             # cha-wa-n
    ("きょう", 2),               # きょ・う (yōon fuses; う is its own mora)
    # long vowel mark ー
    ("コーヒー", 4),             # コ・ー・ヒ・ー
    ("ラーメン", 4),             # ラ・ー・メ・ン
    # iteration marks
    ("こゝろ", 3),               # こ・ゝ・ろ
    # punctuation / spaces / kanji ignored
    ("秋の夕日にっぽりやけて…", 8),  # kana only: の=1, にっぽりやけて=7; kanji/punct skipped
    # classic basho onaji (kana-only version)
    ("かわずとびこむ", 7),           # ka-wa-zu-to-bi-ko-mu = 7 (middle line of Bashō)
]

# The famous Bashō haiku written in kana: furui ike / kawazu tobikomu / mizu no oto
BASHO = "ふるいけや\nかわずとびこむ\nみずのおと"

HAOKU_OK = "古池や"  # kanji ignored -> only や counts


def test_morae():
    bad = [(t, e, morae(t)) for t, e in CASES if morae(t) != e]
    assert not bad, f"wrong mora counts: {bad}"


def test_basho():
    assert pattern(BASHO) == [5, 7, 5]
    assert is_haiku(BASHO)


def test_kireji_line():
    # 古池や = only kana や => 1 mora counted (kanji skipped by design)
    assert morae("古池や") == 1


if __name__ == "__main__":
    bad = [(t, e, morae(t)) for t, e in CASES if morae(t) != e]
    for t, e, g in bad:
        print(f"FAIL {t!r}: expected {e}, got {g}")
    print("basho:", pattern(BASHO))
    print("failures:", len(bad))
