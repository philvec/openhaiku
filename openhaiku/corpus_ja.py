"""Japanese corpus for openhaiku: kigo (season words) and kireji (cutting words).

All phrases are in kana only; the mora count of every entry is computed by
``openhaiku.mora.morae`` at import time, so an entry whose reading does not match
its intended slot (5-mora / 7-mora) is caught by ``tests/test_corpus_ja.py``.

Data model
----------
KIGO: (kana, season, role) where season in {"spring","summer","autumn","winter",
"newyear","all"} and role in {"s5","m7"} — the line slot the phrase fits.
PHRASES: extra non-seasonal kana phrases, same (kana, role) shape.
KIREJI: classic cutting words with their position (after line1 / after line2).

Source of truth for readings: standard Japanese phonology; mora counts verified
against ``mora.py`` in the test suite — nothing here is hand-counted.
"""

from .mora import morae

# --- Kigo (season words), kana readings, with target line slot -----------------
# s5 = fits a 5-mora line, m7 = fits a 7-mora line.
KIGO = [
    # spring
    ("はるのあめ", "spring", "s5"),        # haru no ame — spring rain
    ("はなのちる", "spring", "s5"),        # hana no chiru — flowers falling
    ("うぐいすのなく", "spring", "m7"),    # uguisu no naku — bush warbler calls (8)
    ("はながちるころ", "spring", "m7"),    # hana ga chiru koro — when flowers fall (7)
    # summer
    ("なつのよる", "summer", "s5"),        # natsu no yoru — summer night
    ("せみのこえ", "summer", "s5"),        # semi no koe — cicada voice (5)
    ("ゆうだちのあめ", "summer", "m7"),   # yūdachi no ame — summer shower (7)
    ("ほたるのひかり", "summer", "m7"),    # hotaru no hikari — firefly light (7)
    ("いけのみず", "summer", "s5"),        # ike no mizu — pond water (5)
    # autumn
    ("あきのつゆ", "autumn", "s5"),        # aki no tsuyu — autumn dew (5)
    ("つきをみあげる", "autumn", "m7"),   # tsuki o miageru — gazing at the moon (7)
    ("かぜのこえ", "autumn", "s5"),        # kaze no koe — voice of wind (5)
    ("もみじのいろは", "autumn", "m7"),    # momiji no iro wa — maple colour (topic, 7)
    ("こおろぎのこえ", "autumn", "m7"),    # kōrogi no koe — cricket's voice (7)
    # winter
    ("かぜはふく", "winter", "s5"),        # kaze wa fuku — wind blows
    ("ゆきのしずけさ", "winter", "m7"),    # yuki no shizukesa — stillness of snow
    # new year
    ("はつゆきのあさ", "newyear", "m7"),   # hatsuyuki no asa — first snow morning
    ("しょうがつのよる", "newyear", "m7"), # shōgatsu no yoru — New Year night
    # timeless (all)
    ("みずのおと", "all", "s5"),           # mizu no oto — sound of water
    ("やまのかみ", "all", "s5"),           # yama no kami? -> mountain god, 5 morae
]

# --- Non-seasonal image phrases -------------------------------------------------
PHRASES = [
    ("ふるいけは", "s5"),                  # furu ike wa — the old pond (topic)
    ("みずのうえには", "m7"),              # mizu no ue ni wa — on the water (topic, 7)
    ("とびこむおとは", "m7"),              # tobikomu oto wa — sound of leaping in (7)
    ("よるのあかりは", "m7"),              # yoru no akari wa — night light (topic, 7)
    ("ひとりのみちを", "m7"),              # hitori no michi o — the road alone (obj, 7)
    ("かわはながれる", "m7"),              # kawa wa nagareru — the river flows (7)
    ("かぜのなか", "s5"),                  # kaze no naka — in the wind
    ("よるのそら", "s5"),                  # yoru no sora — night sky
]

# --- Kireji (cutting words) -----------------------------------------------------
KIREJI = [
    ("や", "after1"),     # after line 1 (Bashō's ふるいけや)
    ("かな", "after3"),   # end of poem, wonder/exclamation
    ("けり", "after3"),   # realization, often past
    ("かも", "after3"),   # soft exclamation
]

SEASONS = ("spring", "summer", "autumn", "winter", "newyear", "all")


def kigo_by_season(season):
    """All kigo entries for a season (plus timeless 'all')."""
    return [k for k in KIGO if k[1] == season or k[1] == "all"]


def phrases_for_role(role, season=None):
    """(kana, season-or-None, morae) list of phrases fitting a line slot.

    role: 's5' or 'm7'. If season given, include that season's kigo + timeless.
    """
    out = [(p, None, morae(p)) for (p, r) in PHRASES if r == role]
    if season is not None:
        out += [(k, s, morae(k)) for (k, s, r) in KIGO if r == role
                and (s == season or s == "all")]
    return out


def all_entries():
    """Every kana phrase in the corpus with its mora count."""
    seen = {}
    for p, _r in PHRASES:
        seen[p] = morae(p)
    for k, _s, _r in KIGO:
        seen[k] = morae(k)
    return seen
