"""Zapis mieszany kana/kanji (ROADMAP #7, iter 23-24).

Tradycyjny haiku japoński zapisuje się kana zmieszanymi kanji: rzeczowniki i
czasowniki zapisujemy kanji, partie gramatyczne (partikuly, kireji) oraz
czytanki pozostawiamy hiraganą. Moduł nie zna metrum — mora.morae() liczy z
czystych czytanek kana; tu tylko ZAPIS.

ZASADA SPÓJNOŚCI (iter 24): do KANJI_MAP trafia wyłącznie klucz kana, którego
konwersja jest w pełni odwracalna — reading_lines(to_kanji_mix(x)) == x dla
całego korpusu (test_morae_stable_after_conversion). Partikuły (の, は, を...)
nigdy nie występują jako wartości mapy; pojedyncze kanji o czytance zbieżnej z
częstym ciągiem kana (野=の, 火=ひ w ひかり, 雪 vs ゆく) do mapy NIE trafiają.

KANJ → KANA: reading_lines() odwraca mapę i rozwija kanji z powrotem do kana,
żeby metrum dało się policzyć także z wersji mieszanej. Rōmaji (Hepburn) przez
romaji().
"""

from __future__ import annotations

import re

# KANA -> KANJI; longest-match. Tylko hasła w pełni odwracalne w kontekście
# korpusu corpus_ja (zweryfikowane testem round-trip na wszystkich wpisach).
KANJI_MAP: dict[str, str] = {
    # --- zespoły wielomoraowe (grają przed krótszymi prefiksami) ---
    "みずのおと": "水音",
    "ゆきどける": "雪解く",
    "ふるいけ": "古池",
    "とびこむ": "飛込む",
    # --- pojedyncze hasła o czytance jednoznacznej w korpusie ---
    "みず": "水",
    "かわず": "蛙",
    "せみ": "蝉",
    "こえ": "声",
    "かぜ": "風",
    "あき": "秋",
    "つゆ": "露",
    "うみ": "海",
    "ゆめ": "夢",
    "ほし": "星",
}

# Odwrotna: kanji -> kana (do liczenia morae z tekstu mieszanego)
_KANA_OF = {v: k for k, v in KANJI_MAP.items()}

_HONYOMI: dict[str, str] = {  # odczyty on'yomi (publikacje / indeksy)
    "古": "コ", "池": "チ", "水": "スイ", "音": "オン", "蛙": "ワ",
    "飛": "ヒ", "込": "コミ", "蝉": "セミ", "雪": "セツ", "解": "カイ",
    "風": "フウ", "秋": "シュウ", "露": "ロ", "海": "カイ", "夢": "ム",
    "星": "セイ",
}

# Hepburn: kana -> rōmaji (digrafy first)
_HEPBURN = {
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "を": "wo", "ん": "n",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
    "ゃ": "ya", "ゅ": "yu", "ょ": "yo", "っ": "t",
}

_ROMAJI_KANA = re.compile(
    "|".join(sorted(_HEPBURN, key=len, reverse=True)))


def to_kanji_mix(kana: str) -> str:
    """Zamień kana na zapis mieszany (kanji + kana), longest-match."""
    keys = sorted(KANJI_MAP, key=len, reverse=True)
    out: list[str] = []
    i = 0
    while i < len(kana):
        for k in keys:
            if kana.startswith(k, i):
                out.append(KANJI_MAP[k])
                i += len(k)
                break
        else:
            out.append(kana[i])
            i += 1
    return "".join(out)


def reading_lines(mixed: list[str]) -> list[str]:
    """Rozwiń zapis mieszany z powrotem do kana (do liczenia morae)."""
    keys = sorted(_KANA_OF, key=len, reverse=True)
    res: list[str] = []
    for line in mixed:
        out: list[str] = []
        i = 0
        while i < len(line):
            for k in keys:
                if line.startswith(k, i):
                    out.append(_KANA_OF[k])
                    i += len(k)
                    break
            else:
                out.append(line[i])
                i += 1
        res.append("".join(out))
    return res


def mixed_lines(lines: list[str]) -> list[str]:
    """Wersja mieszana całego wiersza haiku."""
    return [to_kanji_mix(l) for l in lines]


def romaji(text: str) -> str:
    """Rōmaji (Hepburn); kanji najpierw rozwijamy do czytanek kana."""
    kane = reading_lines([text])[0] if any(
        0x4E00 <= ord(c) <= 0x9FFF for c in text) else text
    return _ROMAJI_KANA.sub(lambda m: _HEPBURN[m.group()], kane)


if __name__ == "__main__":
    w = ["ふるいけや", "かわずとびこむ", "みずのおとかな"]
    m = mixed_lines(w)
    print("\n".join(m))
    print(romaji("".join(m)))
