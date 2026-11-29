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

import re

# Every mora-bearing character (see _is_kana) plus the prolonged sound mark ー,
# as a regex: ``KANA_RE.findall(line)`` strips punctuation, kanji and ASCII.
KANA_RE = re.compile(r"[\u3041-\u3096\u30A1-\u30FAゝゞヽヾー]")

# Small kana that fuse with the preceding mora (yōon / foreign combos).
SMALL_FUSING = set("ゃゅょゎャュョヮ"
                   # katakana-only small vowels used in loanwords: ィェォ etc.
                   "ぃぇぉゥォヰェ")

# Map a full kana to its consonant base (row) for yōon fusion checks.
_KANA_BASE: dict[str, str] = {}
_ROWS = [
    ("か", "き", "く", "け", "こ"),
    ("が", "ぎ", "ぐ", "げ", "ご"),
    ("さ", "し", "す", "せ", "そ"),
    ("ざ", "じ", "ず", "ぜ", "ぞ"),
    ("た", "ち", "つ", "て", "と"),
    ("だ", "ぢ", "づ", "で", "ど"),
    ("な", "に", "ぬ", "ね", "の"),
    ("は", "ひ", "ふ", "へ", "ほ"),
    ("ば", "び", "ぶ", "べ", "ぼ"),
    ("ぱ", "ぴ", "ぷ", "ぺ", "ぽ"),
    ("ま", "み", "む", "め", "も"),
    ("や", "ゆ", "よ"),
    ("ら", "り", "る", "れ", "ろ"),
    ("わ",),
]
_ROWS_K = [
    ("カ", "キ", "ク", "ケ", "コ"),
    ("ガ", "ギ", "グ", "ゲ", "ゴ"),
    ("サ", "シ", "ス", "セ", "ソ"),
    ("ザ", "ジ", "ズ", "ゼ", "ゾ"),
    ("タ", "チ", "ツ", "テ", "ト"),
    ("ダ", "ヂ", "ヅ", "デ", "ド"),
    ("ナ", "ニ", "ヌ", "ネ", "ノ"),
    ("ハ", "ヒ", "フ", "ヘ", "ホ"),
    ("バ", "ビ", "ブ", "ベ", "ボ"),
    ("パ", "ピ", "プ", "ペ", "ポ"),
    ("マ", "ミ", "ム", "メ", "モ"),
    ("ヤ", "ユ", "ヨ"),
    ("ラ", "リ", "ル", "レ", "ロ"),
    ("ワ",),
]
for _row_t in _ROWS + _ROWS_K:
    for _k in _row_t:
        _KANA_BASE[_k] = _k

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
    prev_base = ""                      # the consonant of the previous full kana
    for ch in text:
        if ch == "っ" or ch == "ッ":
            n += 1                      # geminate = one mora
            prev_base = ""
            continue
        if ch == "ん" or ch == "ン":
            n += 1
            prev_base = ""
            continue
        if ch == "ー":                  # prolonged sound mark
            n += 1
            prev_base = ""
            continue
        if _is_kana(ch):
            if ch in SMALL_FUSING and n > 0 and prev_base:
                # yōon: small ゃゅょゎ fuses with a preceding full kana (one of
                # the rows in _KANA_BASE) -> one mora, not two.
                prev_base = ""
                continue
            n += 1
            prev_base = _KANA_BASE.get(ch, "")
            continue
        # anything else (kanji, punctuation, spaces, ASCII) is skipped
        prev_base = ""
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
