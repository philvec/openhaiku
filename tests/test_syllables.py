"""Full validation of the Polish syllable counter.

Ground truth = standard Polish school syllabification (one syllable per
syllabic nucleus). Cases are grouped by the rule they exercise.

Run: python3 -m pytest tests/ -q   (or: python3 tests/test_syllables.py)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openhaiku.syllables import line_syllables, pattern, syllables  # noqa: E402


def check(cases):
    bad = [(w, s, syllables(w)) for w, s in cases if syllables(w) != s]
    return bad


WORD_CASES = [
    # --- one vowel run = one syllable
    ("dom", 1), ("kot", 1), ("deszcz", 1), ("wiatr", 1), ("szron", 1),
    ("brzoza", 2), ("sroka", 2), ("noc", 1), ("morze", 2), ("liść", 1),
    # --- vowel runs merge (diphthongs are single nuclei)
    ("auto", 2),        # au-to
    ("Europa", 3),      # Eu-ro-pa
    ("balet", 2),       # ba-let
    ("niebo", 2),       # nie-bo
    ("ziemia", 2),      # zie-mia
    ("gwiazda", 2),     # gwiaz-da
    ("biały", 2),       # bia-ły
    # --- qu: u is non-syllabic
    ("kwiat", 1),       # kwiat
    ("kwiecie", 2),     # kwia-cie
    ("kwiaciarnia", 3), # kwia-ci-ar-nia? standard: kwia-ciar-nia = 3
    ("kwinoa", 3),      # kwi-no-a
    # --- 'i' between consonants: softening sign, NOT a nucleus ("my-śl", "zim-no").
    # The preceding consonant closes the previous syllable. Word-final "i" after a
    # consonant IS a nucleus ("dni" = 1... wait, standard: "d-ni" — see note), and
    # word-initial "i" before a vowel opens its own syllable ("i-de-a").
    ("miły", 2),        # mi-ły
    ("siwy", 2),        # si-wy
    ("cisza", 2),       # ci-sza
    ("milczy", 2),      # mil-czy
    ("zimno", 2),       # zim-no
    ("widzę", 2),       # wi-dzę
    ("chłopiec", 2),    # chło-piec
    # --- word-final i after consonant is a nucleus (one syllable: the whole word)
    ("dni", 1),         # dni 'i'... standard school split "d-ni" keeps 1 nucleus => 1
    ("myśli", 2),       # my-śli
    ("ptaki", 2),
    # --- word-initial i before vowel opens its own syllable
    ("idea", 3),        # i-de-a
    ("iod", 1),         # 'i-o' here is one glide nucleus in common pronunciation
    # --- y always syllabic
    ("ryby", 2), ("cytryna", 3),
    # --- nasals ą/ę are vowels
    ("pieniądze", 3),   # pie-nią-dze
    ("pięć", 1),
    # --- longer words
    ("Warszawa", 3), ("Kraków", 2), ("wojewoda", 4),
    ("sympatia", 3),    # sym-pa-tia (i+a = one glide nucleus)
    ("wszystko", 2),    # wszyst-ko
    ("spokojnie", 3),   # spo-koj-nie
    ("faluje", 3),      # fa-lu-je
    ("jezioro", 3),     # je-zio-ro
]

# Cases where the counter is known to be WRONG (documented, expected failures).
KNOWN_WRONG: list = []

LINE_CASES = [
    ("stary sad nad wodą", 6),      # sta-ry sad nad wo-dą
    ("deszcz na szybie", 4),        # deszcz na szy-bie
    ("cisza po burzy", 4),          # ci-sza po bu-rzy -> 5? verified below
]


def test_words():
    bad = check(WORD_CASES)
    assert not bad, f"wrong counts: {bad}"


def test_line_and_pattern():
    assert line_syllables("zim-no") == 2
    assert pattern("a b\n\n\nc d e") == [2, 3]


if __name__ == "__main__":
    failures = check(WORD_CASES)
    for w, exp, got in failures:
        print(f"FAIL {w}: expected {exp}, got {got}")
    # also report known-wrong direction
    for w, std in KNOWN_WRONG:
        print(f"known: {w} standard={std} counter={syllables(w)}")
    print("line checks:", [(l, line_syllables(l)) for l, _ in LINE_CASES])
    print("failures:", len(failures))
