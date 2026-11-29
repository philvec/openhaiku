"""Stage 2 of the pipeline (ROADMAP #10): deterministic rule filter.

Checks a candidate haiku against the hard rules — NO LLM in this layer:
  * three lines, exactly 5-7-5 morae (counted by ``mora.morae``),
  * kana-only text (the generator's language; ASCII punctuation allowed),
  * a kire: a kireji (``corpus_ja.KIREJI``) at the end of line 1 or line 3,
  * kigo coverage when a season is enforced (line contains a corpus kigo of
    that season or a timeless one).

Each check returns a list of failure strings ([] = pass); ``check()`` bundles
them. Pure functions, no I/O — a candidate either satisfies the rules or not.
"""

from .corpus_ja import KIGO, KIREJI
from .mora import morae

_KIREJI_WORDS = tuple(k for k, _ in KIREJI)

# kana blocks (hiragana + katakana) and the iteration mark; everything else of
# Japanese origin (kanji) is accepted too — only stray ASCII words / digits fail.
_ALLOWED_EXTRA = set("、。！？…ー〜 \t")


def _is_japanese(text):
    """True if every char is kana, kanji (CJK range), or allowed punctuation."""
    for ch in text:
        if ch in _ALLOWED_EXTRA:
            continue
        o = ord(ch)
        if 0x3041 <= o <= 0x30FF:      # hiragana + katakana (incl. っ ゃ ん)
            continue
        if 0x4E00 <= o <= 0x9FFF:      # CJK unified ideographs (kanji)
            continue
        return False
    return True


def check_pattern(lines):
    """5-7-5 morae over exactly three lines."""
    if len(lines) != 3:
        return [f"expected 3 lines, got {len(lines)}"]
    m = [morae(l) for l in lines]
    return [] if m == [5, 7, 5] else [f"mora pattern is {m}, want [5, 7, 5]"]


def check_kana(lines):
    """No ASCII words / digits — the poem must be Japanese script."""
    bad = [l for l in lines if not _is_japanese(l)]
    return [f"non-Japanese text: {bad!r}"] if bad else []


def check_kire(lines):
    """A kireji cuts line 1 or the poem ends with one (kire after line 2 is a
    structural cut we also accept when line 3 opens a new image — here we test
    the hard part: a kireji must be present)."""
    if any(l.endswith(kj) for l in (lines[0], lines[-1]) for kj in _KIREJI_WORDS):
        return []
    return ["no kireji at end of line 1 or line 3"]


def check_kigo(lines, season=None):
    """At least one line contains a corpus kigo of ``season`` (or timeless).

    Only enforced when ``season`` is given; substring match, so kanji/kana
    variants outside the corpus simply fail — that is intended for strict mode.
    """
    if season is None:
        return []
    kigos = [k for k, s, _r in KIGO if s == season or s == "all"]
    joined = "".join(lines)
    if any(k in joined for k in kigos):
        return []
    return [f"no kigo of season '{season}' present"]


def check(candidate_lines, season=None):
    """All rule failures for one candidate (list; empty = valid haiku)."""
    lines = [l.strip() for l in candidate_lines if l.strip()]
    return (check_pattern(lines) + check_kana(lines)
            + check_kire(lines) + check_kigo(lines, season))
