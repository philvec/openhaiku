"""Testy warstwy kanji (ROADMAP #7, iter 23)."""
import sys
sys.path.insert(0, ".")

from openhaiku.corpus_ja import KIGO, PHRASES, all_entries
from openhaiku.kanji import KANJI_MAP, mixed_lines, reading_lines, to_kanji_mix
from openhaiku.mora import morae


def test_basic_map():
    assert to_kanji_mix("ふるいけや") == "古池や"
    assert to_kanji_mix("みずのおとかな") == "水音かな"
    assert to_kanji_mix("かわずとびこむ") == "蛙飛込む"
    assert to_kanji_mix("せみのこえ") == "蝉の声"


def test_morae_stable_after_conversion():
    """Kanji nie zmienia metrum: mora.morae liczy z czytanek kana."""
    for p in all_entries():
        m = to_kanji_mix(p)
        # po zamianie przywracamy czytanki i porownujemy morae
        back = reading_lines([m])[0]
        assert morae(back) == morae(p), (p, m, back)


def test_grammar_stays_kana():
    """Partikuly i kireji nigdy nie ida do kanji."""
    for kj in ("や", "かな", "けり", "かも"):
        line = "ゆき" + kj
        mixed = to_kanji_mix(line)
        assert mixed.endswith(kj), (line, mixed)
        assert "の" not in KANJI_MAP and "は" not in KANJI_MAP


def test_longest_key_wins():
    # 'みず' musi grac przed 'み'; 'ゆきどける' przed 'ゆき'
    assert to_kanji_mix("みず") == "水"
    assert to_kanji_mix("ゆきどける") == "雪解く"


def test_mixed_lines_roundtrip():
    lines = ["ふるいけや", "かわずとびこむ", "みずのおとかな"]
    mixed = mixed_lines(lines)
    assert any(0x4E00 <= ord(c) <= 0x9FFF for c in "".join(mixed))
    back = reading_lines(mixed)
    assert [morae(l) for l in back] == [5, 7, 7]


def test_no_kanji_in_default_mode():
    """generator() bez mixed zwraca czyste kane (brak kanji)."""
    from openhaiku.generator import generate
    h = generate(seed=1)
    assert all(not (0x4E00 <= ord(c) <= 0x9FFF) for c in "".join(h["lines"]))


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print("OK", fn.__name__)
    print(f"{len(fns)} testy kanji OK")
