"""Polish syllable counting.

Polish syllabification is vowel-group based: every maximal run of syllabic
vowels forms exactly one syllable ("hi-ko-na-ta" = 4, "wszyst-ko" = 2).

Non-syllabic / special cases handled explicitly:

  * ``qu`` — the ``u`` belongs to the /kw/ onset ("kwiat"), so it opens no syllable.
  * ``i`` between two consonants is a softening sign, not a vowel
    ("mi-ły", "si-wy", "mil-czy"). Word-final ``i`` after a consonant IS a
    vowel ("dni" = 2), and word-initial ``i`` before a vowel opens its own
    syllable ("idea" = 3).
  * Any other vowel immediately followed by a DIFFERENT vowel (hiatus) also
    opens its own syllable — the second vowel starts a new onset-less syllable
    ("kwinoa" = 3, "zbi-o-ry", "trzy-o-wać"). Exceptions: ``i`` before a vowel
    glides ("zie-mia"), and digraphs like ``eu``/``au`` where the pair is one
    nucleus ("Eu-ro-pa", "au-to").

Deterministic, no dependencies, never returns 0 for a non-empty word.
"""

from __future__ import annotations

# Letters that can open a syllable. 'y' is always syllabic in Polish.
VOWELS = set("aąeęoóuuy")
# 'i' counts as a vowel except when it merely softens the consonant before it.
SYLLABIC = VOWELS | {"i"}

# Foreign digraphs treated as a single nucleus when together.
DIGRAPHS = {"eu", "au", "ou"}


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

    # 'i' as a softening sign: consonant _ i _ consonant, where the preceding
    # consonant does NOT close a syllable — i.e. there is no vowel before it in
    # this word... actually in Polish "mi-ły" the 'm' opens the first syllable and
    # 'i' softens it; the nucleus of that syllable IS the (softened) i only when
    # nothing else competes. School rule: C1 i C2 => 'i' is a sign, syllable count
    # comes from remaining nuclei; the word-initial group "mi" forms one syllable
    # WITHOUT its own vowel nucleus beyond the softening i — so it counts as 1:
    # handle by treating sign-i as non-syllabic ONLY when there is another vowel
    # in the word that can serve as the nucleus of an earlier syllable... The
    # simplest correct formulation used by Polish syllabifiers: every C1i cluster
    # at a syllable boundary contributes one syllable, so we keep 'i' syllabic and
    # instead break the run BEFORE it. Implementation: sign-i stays syllabic but
    # forces a syllable break before itself (own run), which yields "mi-ły" = 2.
    for i, ch in enumerate(chars):
        if ch != "i":
            continue
        prev_cons = _is_consonant(chars[i - 1]) if i > 0 else False
        next_cons = _is_consonant(chars[i + 1]) if i + 1 < len(chars) else False
        if prev_cons and next_cons:
            chars[i] = "#"  # syllabic, but starts a new run

    count = 0
    in_run = False
    for i, ch in enumerate(chars):
        if ch == "#":
            count += 1          # softened consonant + i = its own syllable
            in_run = False
            continue
        if ch in SYLLABIC:
            if not in_run:
                count += 1
            in_run = True
            # Hiatus: a vowel followed by a different vowel (not 'i', not a
            # digraph) starts its own syllable — handle by breaking the run.
            nxt = chars[i + 1] if i + 1 < len(chars) else ""
            pair = ch + nxt
            if (
                nxt in SYLLABIC
                and nxt != ch
                and nxt != "i"
                and ch != "i"
                and ch != "*"
                and nxt != "*"
                and pair not in DIGRAPHS
            ):
                in_run = False
        else:
            in_run = False

    return max(count, 1)


def line_syllables(line: str) -> int:
    """Total syllables of one haiku line (whitespace-separated tokens)."""
    return sum(syllables(tok) for tok in line.split())


def pattern(text: str) -> list[int]:
    """Syllable count per line of a whole poem."""
    return [line_syllables(l) for l in text.strip().splitlines() if l.strip()]
