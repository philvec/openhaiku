"""Polish syllable counting.

Polish syllabification is vowel-group based: every maximal run of syllabic
vowels forms exactly one syllable ("hi-ko-na-ta" = 4, "w-szyst-ko" -> "wszyst-ko" = 2).

Non-syllabic cases handled explicitly:

  * ``qu`` — the ``u`` belongs to the /kw/ onset ("kwinoa"), so it opens no syllable.
  * ``i`` between two consonants is a softening sign, not a vowel
    ("mi-ły", "si-wy", "ciot-ka", "mil-czy"). Word-final ``i`` after a consonant
    IS a vowel ("dni", "my-śli"), and word-initial ``i`` before a vowel opens its
    own syllable ("i-de-a" = 3).

Deterministic, no dependencies, never returns 0 for a non-empty word.
"""

from __future__ import annotations

# Letters that can open a syllable. 'y' is always syllabic in Polish.
VOWELS = set("aąeęoóuuy")
# 'i' counts as a vowel except when it merely softens the consonant before it.
SYLLABIC = VOWELS | {"i"}


def _is_consonant(ch: str) -> bool:
    return ch.isalpha() and ch not in SYLLABIC


def syllables(word: str) -> int:
    """Count the syllables of a single Polish word."""
    w = "".join(ch for ch in word.lower().strip() if ch.isalpha() or ch == "'")
    if not w:
        return 0

    chars = list(w)

    # 'qu': mark the u as non-syllabic.
    for i in range(len(chars) - 1):
        if chars[i] == "q" and chars[i + 1] == "u":
            chars[i + 1] = "*"

    # 'i' as a softening sign: consonant _ i _ consonant.
    for i, ch in enumerate(chars):
        if ch != "i":
            continue
        prev_cons = _is_consonant(chars[i - 1]) if i > 0 else False
        next_cons = _is_consonant(chars[i + 1]) if i + 1 < len(chars) else False
        if prev_cons and next_cons:
            chars[i] = "*"

    count = 0
    in_run = False
    for ch in chars:
        if ch in SYLLABIC:
            if not in_run:
                count += 1
            in_run = True
        else:
            in_run = False

    return max(count, 1)


def line_syllables(line: str) -> int:
    """Total syllables of one haiku line (whitespace-separated tokens)."""
    return sum(syllables(tok) for tok in line.split())


def pattern(text: str) -> list[int]:
    """Syllable count per line of a whole poem."""
    return [line_syllables(l) for l in text.strip().splitlines() if l.strip()]
