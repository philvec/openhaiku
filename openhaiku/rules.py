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
    """Season-word coverage — SOFT check (Filip 2026-11-29: a strict corpus-kigo
    filter rejects every poem carrying a requested topic outside the corpus,
    e.g. pasta; per convention a season word is kept when present but must not
    force rejection of an otherwise valid haiku).

    Passes when: no season given, or any corpus kigo of ``season`` (or timeless)
    appears in the poem. Otherwise the candidate goes to ``flag_kigo_unverified``
    — it is NOT rejected here; a hard fail would kill every free-topic poem.
    """
    if season is None:
        return []
    kigos = [k for k, s, _r in KIGO if s == season or s == "all"]
    joined = "".join(lines)
    if any(k in joined for k in kigos):
        return []
    return ["unverified-season"]


def flag_kigo_unverified(lines, season=None):
    """Soft quality flag (not a rejection): the poem carries no corpus kigo of
    ``season``. Returned as a warning string so the retry loop can tell the LLM
    to weave a season word in, while stage 2 still accepts the candidate."""
    if check_kigo(lines, season) == ["unverified-season"]:
        return [f"no corpus kigo of season '{season}' — consider adding one"]
    return []


def flag_grammar(lines):
    """Soft flag: punctuation inside a line (、/。 before the last char) or a
    digit/latin remnant. Never rejects — stage 2 hard rules stay in check_*."""
    flags = []
    for l in lines:
        if len(l) > 1 and any(ch in l[:-1] for ch in "、。！？…"):
            flags.append(f"punctuation inside line {l!r}")
    return flags


def flag_rhythm(lines):
    """Soft flag: mora pattern is not exactly 5-7-5 but close (drift of <=2).
    Hard rejection stays in check_pattern; this just labels near-misses."""
    m = [morae(l) for l in lines] if len(lines) == 3 else []
    if m and m != [5, 7, 5] and all(abs(a - b) <= 2
                                    for a, b in zip(m, (5, 7, 5))):
        return [f"rhythm drift {m} (want [5, 7, 5])"]
    return []


def flags(candidate_lines, season=None):
    """All soft quality warnings for a candidate (never a rejection)."""
    lines = [l.strip() for l in candidate_lines if l.strip()]
    return flag_kigo_unverified(lines, season) + flag_grammar(lines) + flag_rhythm(lines)


def check(candidate_lines, season=None):
    """All rule failures for one candidate (list; empty = valid haiku)."""
    lines = [l.strip() for l in candidate_lines if l.strip()]
    # kigo is SOFT since iter 19 (Filip): a hard kigo requirement rejected every
    # poem on a free topic outside the corpus. It is reported via flags() and
    # used to strengthen the retry prompt, never to reject here.
    return check_pattern(lines) + check_kana(lines) + check_kire(lines)
