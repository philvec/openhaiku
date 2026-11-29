"""Japanese mora counting (モーラ), the unit of the haiku 5-7-5 pattern.

A Japanese poem line is counted in morae, not English/Polish-style syllables:

  * every kana that carries its own beat counts 1: か き る ね こ …
  * yōon (拗音) — small ゃ ゅ ょ after a kana + い/イ is ONE mora together with
    its base: きゃ = 1, ひゃ く = 2 ("hyaku"). Same for small ゎ (をぁ etc.) and
    foreign-kana combinations (ファ = 1).
  * sokuon っ / ッ (geminate consonant) counts as ONE mora: がっこう = 4
    (が・っ・こ・う).
  * moraic nasal ん / ン counts as ONE mora: せんせい = 4 (せ・ん・せ・い).
  * long vowels / lengthened vowels count as ONE mora each: さむさ (no), がく
    せー… e.g. コーヒー = 4 (コ・ー・ヒ・ー).
  * iteration mark ゝ and ヾ count as one mora (they repeat the previous kana).

Kanji are NOT counted directly — this module expects readings in kana. A helper
``count()`` simply ignores anything that is not a mora-bearing character
(punctuation, spaces, kanji without furigana, ASCII) so it can be run over
mixed text safely; for exact counts pass pure-kana readings.

Deterministic, stdlib only.
"""

from __future__ import annotations

# Small kana that fuse with the preceding mora (yōon / foreign combos).
SMALL_FUSING = set("ゃゅょゎャュョヮ"
                   # katakana-only small vowels used in loanwords: ィェォ etc.
                   "ぃぇぉゥォヰェ")

# Mora-bearing characters: all hiragana + katakana (incl. small ones handled
# above), minus the ones explicitly excluded below.
def _is_kana(ch: str) -> bool:
    o = ord(ch)
    return (
        0x3041 <= o <= 0x3096   # hiragana
        or 0x30A1 <= o <= 0x30FA  # katakana
        or ch in "ゝゞヽヾ"       # iteration marks
    )


def morae(text: str) -> int:
    """Count morae in a kana string (kanji/punctuation ignored)."""
    n = 0
    prev_was_long_vowel_katakana = False  # for chained ー handling we don't need it; each ️ is its own mora
    for ch in text:
        if ch == "っ" or ch == "ッ":
            n += 1                      # geminate = one mora
            continue
        if ch == "ん" or ch == "ン":
            n += 1
            continue
        if ch == "ー":                  # prolonged sound mark
            n += 1
            continue
        if _is_kana(ch):
            if ch in SMALL_FUSING and n > 0:
                # fuses with the previous mora; do not add — but only when it
                # really follows a full kana (if text starts small, count it).
                continue
            n += 1
            continue
        # anything else (kanji, punctuation, spaces, ASCII) is skipped
    return n


def line_morae(line: str) -> int:
    """Morae of one poem line."""
    return morae(line)


def pattern(text: str) -> list[int]:
    """Morae per line of a whole poem (blank lines skipped)."""
    return [line_morae(l) for l in text.strip().replace("\n", "\a").split("\a") if l.strip()]


def is_haiku(text: str) -> bool:
    """True when the text follows the 5-7-5 mora pattern."""
    return pattern(text) == [5, 7, 5]
