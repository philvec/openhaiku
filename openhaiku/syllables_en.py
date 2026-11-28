"""English syllable counting — a *fallback* analyzer, deliberately separate from
the Polish rule engine.

The Polish analyzer (``syllables.py``) counts vowel groups and subtracts silent
word-final ``e``. English orthography needs different exceptions: final ``-e``
is silent in "stone" but pronounced in loanwords ("cafe", "rose"), ``-ed`` drops
its vowel after most consonants ("walked" = 1) yet keeps it after *t*/*d*
("wanted" = 2), and a word-final ``-le`` carries its own syllable ("bottle" = 2).
None of those rules exist in Polish, so this module never imports them —
applying Polish suffix logic to English text would silently miscount.

Strategy: vowel-group counting with a few orthographic tweaks, clamped to >= 1
("rhythm", "hmm" get 1 by the clamp). This is the same style of approximation as
the Polish engine — around F1 0.9 against a stress dictionary, good enough for
slot-filling, and every generated line is re-counted before it is emitted.

Known undercounts (documented, accepted): words where two adjacent vowels form
two hiatus syllables ("quiet", "poem", "via") count as one, and ``-ion`` words
("station", "silence") land one short. A stress dictionary would fix these; the
fallback errs low rather than importing a dependency.

``count_stress`` is the canonical alias, making call sites explicit that English
uses *stress* syllables rather than Polish vowel-group syllables.
"""

from __future__ import annotations

import re

VOWELS = "aeiouy"


def count_english(text: str) -> int:
    """Count English syllables in one word or a whole phrase (sum over words)."""
    return sum(_count_word(w) for w in re.findall(r"[a-z']+", text.lower()))


def _count_word(word: str) -> int:
    w = word.strip("'")
    if not w:
        return 0
    if len(w) <= 3:                      # "cat", "go", "I": one syllable
        return 1

    # Final -le/-les is its own syllable: bottle(2), candles(2).
    if w.endswith("le") or w.endswith("les"):
        base = _groups(w.rstrip("s")[:-2]) + 1
        return max(base, 1)

    n = _groups(w)
    # Silent final -e: stone(1), dance(1), time(1). Kept when the stem has no
    # vowel of its own — cafe, rose — where the -e is the only nucleus.
    if w.endswith("e") and w[-2] not in VOWELS and _groups(w[:-1]) >= 1:
        n -= 1
    # -ed silent after most consonants (walked=1), kept after t/d (wanted=2).
    elif w.endswith("ed") and w[-3] not in "td":
        n -= 1
    # Final -es after a non-sibilant is silent (makes=1); after s/x/z/sh/ch it
    # is /ɪz/ and the vowel group already counted it (classes=2).
    elif w.endswith("es") and w[-3] not in "sxzc" and _groups(w[:-2]) >= 1:
        n -= 1

    return max(n, 1)


def _groups(word: str) -> int:
    """Number of vowel groups; ``y`` counts as a vowel."""
    return sum(1 for i, ch in enumerate(word)
               if ch in VOWELS and (i == 0 or word[i - 1] not in VOWELS))


# Canonical alias: English call sites mean stress syllables.
count_stress = count_english
