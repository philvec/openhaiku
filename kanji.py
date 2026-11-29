#!/usr/bin/env python3
"""Iter 23: kanji w korpusie + zapis mieszany kana/kanji (ROADMAP #7).

Warstwa prezentacji: zamienia samohodna kane na kanji wg slownika KANJI_MAP
(zapis hun'yomi, standardowy dla tych slow). Morae liczone sa ZAWSZE z czytanek
kana — mora.morae ignoruje kanji, wiec przed liczeniem przywracamy czytanki.
Zasada bezpieczenstwa: znaki gramatyczne (partikuly, czasowniki pospolite,
kireji) zostaja w kanie — tylko pelne slowa obrazowe zastepujemy kanji.
"""
import re

# kana -> kanji. Klucze to DOKLADNE czytanki z corpus_ja (albo ich podciagi
# slowowe). Tylko rzeczowniki/obrazy; partikuly (は に の を zo), czasowniki
(tobikomu, deru, nagareru, chiru, miru) i kireji zostaja w kanie.
KANJI_MAP = {
    "ふるいけ": "古池",
    "みず": "水",
    "おと": "音",
    "いけ": "池",
    "かわ": "川",
    "せみ": "蝉",
    "こえ": "声",
    "かぜ": "風",
    "ほたる": "蛍",
    "ひかり": "光",
    "よる": "夜",
    "あかり": "灯",
    "つき": "月",
    "ゆき": "雪",
    "しずけさ": "静けさ",
    "はな": "花",
    "はる": "春",
    "なつ": "夏",
    "あき": "秋",
    "ふゆ": "冬",
    "あめ": "雨",
    "うぐいす": "鴬",
    "もみじ": "紅葉",
    "こおろぎ": "蟋蟀",
    "やま": "山",
    "うえ": "上",
    "うみ": "海",
    "まち": "街",
    "でんしゃ": "電車",
    "こども": "子",
    "あさ": "朝",
    "あした": "明旦",
    "ゆうだち": "夕立",
    "とお": "遠",
    "みち": "道",
    "ひ": "日",
    "そら": "空",
    "こと": "琴",
    "ゆきどける": "雪解く",
    "なごり": "名残",
    "はかなき": "儚き",
    "ことし": "今年",
    "あかるい": "明るい",
    "つめたき": "冷たき",
    "ひとりの": "一人の",
}
KANJI_MAP["よあけ"] = "夜明け"

# longest-first, zlozone klucze przed prostymi (np. ゆきどkeru przed ゆき)
_KEYS = sorted(KANJI_MAP, key=len, reverse=True)


def to_kanji_mix(line):
    """Zamien znane slowa kana na kanji; gramatyka zostaje w kanie.

    Tokenizacja lewo-prawo, najdluzszy pasujacy klucz KANJI_MAP wygrywa (np.
    'みず' przed 'み'). Partikuly, czasowniki i kireji nie sa w slowniku, wiec
    zostaja w kanie. Znaki poza kana zostaja przepuszczane bez zmian.
    """
    out = []
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        matched = None
        if "\u3041" <= ch <= "\u3096":     # pelna hiragana startuje slowo
            for k in _KEYS:                # _KEYS posortowane malejaco po dlugosci
                if line.startswith(k, i):
                    matched = k
                    break
        if matched:
            out.append(KANJI_MAP[matched])
            i += len(matched)
        else:
            out.append(ch)
            i += 1
    return "".join(out)



def mixed_lines(lines):
    """Wiersze w zapisie mieszanim (kanji + kana)."""
    return [to_kanji_mix(l) for l in lines]


def reading_lines(lines):
    """Odwrotnosc: przywraca czytanki kana (string-mapping kanji->kana, pierwsze
    wystapienie klucza); niezmapowane znaki zostaja. Do liczenia morae."""
    rev = {}
    for k in _KEYS:
        v = KANJI_MAP[k]
        rev.setdefault(v, k)
    out = "".join(lines) if isinstance(lines, str) else "\n".join(lines)
    for v, k in sorted(rev.items(), key=lambda x: -len(x[0])):
        out = re.sub(re.escape(v), k, out)
    return out.split("\n")
