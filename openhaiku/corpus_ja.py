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
    ("はるのあめ", "spring", "s5"),        # haru no ame — spring rain (5)
    ("はなのちる", "spring", "s5"),        # hana no chiru — flowers falling (5)
    ("うぐいすのこえ", "spring", "m7"),    # uguisu no koe — bush warbler's voice (7)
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
    ("ゆきのしずけさ", "winter", "m7"),    # yuki no shizukesa — stillness of snow (7)
    ("ゆきのいろ", "winter", "s5"),      # fubuki no yoru — blizzard night (5)
    ("つめたきあした", "winter", "m7"),    # tsumetaki asita — cold morning (7)
    # new year
    ("はつゆきのあさ", "newyear", "m7"),   # hatsuyuki no asa — first snow morning
    ("しょうがつのよる", "newyear", "m7"), # shōgatsu no yoru — New Year night
    # timeless (all)
    ("みずのおと", "all", "s5"),           # mizu no oto — sound of water (5)
    ("やまのこえ", "all", "s5"),         # yama no ue ni — above the mountain (5)
    ("とおくのやまは", "all", "m7"),       # tooku no yama wa — the distant mountain (topic, 7)
]

# --- Non-seasonal image phrases -------------------------------------------------
PHRASES = [
    ("ふるいけは", "s5"),                  # furu ike wa — the old pond (topic)
    ("みずのうえには", "m7"),              # mizu no ue ni wa — on the water (topic, 7)
    ("とびこむおとは", "m7"),              # tobikomu oto wa — sound of leaping in (7)
    ("よるのあかりは", "m7"),              # yoru no akari wa — night light (topic, 7)
    ("ひとりのみちを", "m7"),              # hitori no michi o — the road alone (obj, 7)
    ("かわはながれる", "m7"),              # kawa wa nagareru — the river flows (7)
    ("かぜのなか", "s5"),                  # kaze no naka — in the wind (5)
    ("よるのそら", "s5"),                  # yoru no sora — night sky (5)
    ("なつのおと", "s5"),                # aki no kaze wa — autumn wind (topic, 5)
    ("ことしのなつは", "m7"),              # kotoshi no natsu wa — this summer (topic, 7)
    ("つきはしずかに", "m7"),            # tsuki wa shikata naku — the moon, resigned (7)
    ("あかるいよるの", "m7"),              # akarui yoru no — of a bright night (7)
    # extra image phrases (expand --topic coverage); mora counts verified by tests
    ("ことのおと", "s5"),                  # koto no oto — sound of a koto (5)
    ("やまのうえに", "s6"),                # yama no ue ni — on the mountaintop (6)
    ("うみぞしずかに", "m7"),              # umi zo shizuka ni — the sea, quietly (7)
    ("ひかりのなかへ", "m7"),              # hikari no naka e — into the light (7)
    ("みちのゆききは", "m7"),              # michi no yukiki wa — coming and going of the road (7)
    ("とおみちゆきて", "m7"),              # toori michi yukite — having gone along the road (7)
    # iter 20: phrases for the semantic theme pools (ROADMAP #6); mora counts by tests
    ("はかなきもの", "m7"),                # hakanaki mono — ephemeral thing (7)
    ("ゆきどける", "s5"),                  # yukidokeru — the snow melts (5)
    ("はなのなごり", "m7"),                # hana no nagori — the flowers' remains (7)
    ("まちのなかの", "m7"),                # machi no naka no — in the middle of town (7)
    ("よあけのみせ", "m7"),                # yoake no mise — shop at daybreak (7)
    ("でんしゃのおと", "m7"),              # densha no oto — sound of a train (7)
    ("こどものこえ", "m7"),                # kodomo no koe — child's voice (7)
    ("わらうこども", "m7"),                # warau kodomo — laughing child (7)
    ("あそびにでる", "s6"),                # asobi ni deru — off to play (6)
]

# --- Optional topical tags ------------------------------------------------------
# topic -> phrases whose reading evokes it. Used by generate(topic=...) / --topic
# to weight phrase choice toward a subject. Phrases keep their exact mora slot;
# topics only bias selection, never change the 5-7-5 pattern.
TOPICS = {
    "koto":   {"ことのおと"},
    "hikari": {"ほたるのひかり", "よるのあかりは", "つきをみあげる",
               "ひかりのなかへ", "あかるいよるの", "ゆきのいろ"},
    "michi":  {"ひとりのみちを", "みちのゆききは", "とおみちゆきて"},
    "sound":  {"ことのおと", "みずのおと", "せみのこえ", "かぜのこえ",
               "うぐいすのこえ", "こおろぎのこえ", "とびこむおとは"},
    "quiet":  {"ゆきのしずけさ", "うみぞしずかに", "つきはしずかに",
               "ふるいけは", "いけのみず"},
    # iter 20: semantic theme pools (ROADMAP #6) — transience, city, childhood
    "transience": {"はかなきもの", "ゆきどける", "はなのなごり", "はながちるころ",
                   "つきはしずかに", "みちのゆききは"},
    "city":  {"まちのなかの", "よあけのみせ", "でんしゃのおと", "よるのあかりは",
              "ひとりのみちを"},
    "childhood": {"こどものこえ", "わらうこども", "あそびにでる"},
}

# English synonyms -> corpus topic tag. Free-form --topic (ROADMAP #10: the
# topic is given semantically, not as a raw tag) is normalised through this map
# before looking up TOPICS. Kept lowercase; multi-word keys allowed.
TOPIC_SYNONYMS = {
    "silence": "quiet", "stillness": "quiet", "calm": "quiet", "quietly": "quiet",
    "cisza": "quiet", "spokój": "quiet", "spokoj": "quiet",
    "światło": "hikari", "light": "hikari", "lamp": "hikari", "moonlight": "hikari",
    "blask": "hikari", "księżyc": "hikari", "ksiezyc": "hikari", "sunlight": "hikari",
    "droga": "michi", "road": "michi", "path": "michi", "street": "michi",
    "szlak": "michi", "trail": "michi", "avenue": "michi",
    "dźwięk": "sound", "dzwiek": "sound", "noise": "sound", "voice": "sound",
    "echo": "sound", "otok": "sound", "głos": "sound", "glos": "sound",
    "harp": "koto", "lyre": "koto", "cytra": "koto",
    # iter 20: aliases for the new pools (ROADMAP #6)
    "shizukesa": "quiet", "hakanasa": "transience", "ephemerality": "transience",
    "efemerycznosc": "transience", "efemeryczność": "transience",
    "przemijanie": "transience", "ulotnosc": "transience", "ulotność": "transience",
    "transient": "transience", "fleeting": "transience", "mono no aware": "transience",
    "machinaka": "city", "machi": "city", "miasto": "city", "town": "city",
    "urban": "city", "metro": "city", "cityscape": "city", "dziedzica": "city",
    "kodomo": "childhood", "dziecko": "childhood", "dzieci": "childhood",
    "child": "childhood", "children": "childhood", "kids": "childhood",
    "childhood": "childhood", "dziecinstwo": "childhood", "dzieciństwo": "childhood",
}


def topic_phrase_set(topic):
    """Set of kana phrases tagged with a topic, or None for unknown/empty topic.

    Accepts a raw TOPICS key (e.g. "hikari") or any English/Polish synonym
    mapped through TOPIC_SYNONYMS (e.g. "moonlight" -> hikari). Unknown topics
    return None, which simply means "no topical bias".
    """
    if not topic:
        return None
    t = topic.strip().lower()
    if t not in TOPICS and t in TOPIC_SYNONYMS:
        t = TOPIC_SYNONYMS[t]
    return TOPICS.get(t)


def resolve_topic(topic):
    """Canonical TOPICS key for a free-form topic string, or None."""
    if not topic:
        return None
    t = topic.strip().lower()
    if t in TOPICS:
        return t
    return TOPIC_SYNONYMS.get(t)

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
