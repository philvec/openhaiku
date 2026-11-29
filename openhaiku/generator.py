"""Hitch-Haiku-style generator: pick corpus phrases to fit the 5/7/5 mora pattern.

Output is JAPANESE kana (per project goal — Hitch Haiku, ICEC 2008). The metric
unit is the mora (``mora.py``); the corpus (``corpus_ja.py``) supplies s5/m7 slots.

Line model:
  line1: an s5 phrase; if it is 3 morae long, kireji や (2 morae) may complete it
         and cut after line 1 (Basho's ふるいけや pattern).
  line2: an m7 phrase, exactly 7 morae.
  line3: an m7 or s5 phrase; a sentence-final kireji (かな/けり/かも, 2 morae) may
         complete a 5-mora phrase into a 7-mora closing line.

Weighting: phrases sharing a category tag get a weight bonus (start of semantic
relatedness — Hitch Haiku's link-weight idea); phrases are sampled without
replacement so no word repeats inside one haiku.

CLI: ``python3 -m openhaiku --seed 42 --count 3``
"""

import random

from .corpus_ja import KIREJI, phrases_for_role, topic_phrase_set
from .mora import morae

# Kireji mora cost (kana reading): や=2, かな=2, けり=2, かも=2.
KIREJI_MORA = {k: morae(k) for k, _pos in KIREJI}
KIREJI_AFTER1 = [k for k, pos in KIREJI if pos == "after1"]
KIREJI_AFTER3 = [k for k, pos in KIREJI if pos == "after3"]

# Category tags per phrase — start small (water/pond/frog world of Basho's pond),
# extend as the corpus grows. Keys are exact kana phrases.
CATEGORIES = {
    "ふるいけは": {"pond", "water"},
    "みずのおと": {"water", "sound"},
    "いけのみず": {"pond", "water"},
    "みずのうえには": {"water"},
    "とびこむおとは": {"water", "frog", "sound"},
    "かわはながれる": {"water", "river"},
    "せみのこえ": {"sound", "summer"},
    "かぜのこえ": {"sound", "wind"},
    "ほたるのひかり": {"light", "summer"},
    "よるのあかりは": {"light"},
    "つきをみあげる": {"light", "sky"},
    "ゆきのしずけさ": {"winter", "quiet"},
}

BASE_WEIGHT = 1.0
CATEGORY_BONUS = 2.0  # per shared category with a phrase already in the haiku
TOPIC_BONUS = 20.0    # phrase carries the requested topic (generate(topic=...))


def _categories(phrase):
    """Category set of a phrase, tolerating a trailing kireji."""
    if phrase in CATEGORIES:
        return CATEGORIES[phrase]
    for kj in KIREJI_MORA:
        if phrase.endswith(kj) and phrase[: -len(kj)] in CATEGORIES:
            return CATEGORIES[phrase[: -len(kj)]]
    return set()


def _weight(phrase, chosen_cats, topic=None):
    w = BASE_WEIGHT + CATEGORY_BONUS * len(_categories(phrase) & chosen_cats)
    if topic and phrase in topic:
        w += TOPIC_BONUS
    return w


def _candidates(role, season, used):
    return [c for c in phrases_for_role(role, season) if c[0] not in used]


def _pick(rng, candidates, chosen_cats, target, topic=None):
    """Weighted pick among (kana, season, m) with m == target exactly."""
    pool = [c for c in candidates if c[2] == target]
    if not pool:
        return None
    weights = [_weight(c[0], chosen_cats, topic) for c in pool]
    return rng.choices(pool, weights=weights, k=1)[0]


def _has_kire(lines):
    """True if any line carries a kireji (the haiku has a cut)."""
    return any(any(l.endswith(kj) for kj in KIREJI_MORA) for l in lines)


def repetition_penalty(lines):
    """Fraction of repeated whole phrases (>=2 chars) across the haiku lines.

    One-char particles and kireji (は/に/や...) are excluded, matching the quality
    rule 'no repeated words except prepositions/particles'. 0.0 = clean.
    """
    seen = set()
    dupes = 0
    total = 0
    for line in lines:
        word = line.strip()
        if len(word) < 2:
            continue
        total += 1
        if word in seen:
            dupes += 1
        else:
            seen.add(word)
    return dupes / total if total else 0.0


def quality_report(poem):
    """Quality metrics per skills/iterate.md step 3: pattern, repetitions,
    concreteness (share of lines carrying an image category from CATEGORIES)."""
    lines = poem["lines"]
    concrete = sum(1 for l in lines if _categories(l))
    return {
        "pattern_ok": poem["morae"] == [5, 7, 5],
        "repetition_penalty": repetition_penalty(lines),
        "concrete_share": concrete / len(lines) if lines else 0.0,
    }


def generate(seed=None, season=None, kireji=True, topic=None):
    """Return {"lines": [3 kana strings], "morae": [...], "season", "pattern_ok"}.

    ``topic`` (see corpus_ja.TOPICS) biases phrase choice toward a subject;
    unknown or empty topic behaves exactly like no topic.
    """
    rng = random.Random(seed)
    tset = topic_phrase_set(topic)
    used = set()
    cats = set()
    lines = []
    line_morae = []

    # --- line 1: s5, optionally 3-mora phrase + や -> 5 -------------------------
    cands = _candidates("s5", season, used)
    with_kj = [c for c in cands if c[2] + KIREJI_MORA["や"] == 5] if kireji else []
    p1 = None
    if with_kj and rng.random() < 0.5:
        w = [_weight(c[0], cats, tset) for c in with_kj]
        p1, kj = rng.choices(with_kj, weights=w, k=1)[0], "や"
        lines.append(p1[0] + kj)
        line_morae.append(p1[2] + KIREJI_MORA[kj])
    else:
        p1 = _pick(rng, cands, cats, 5, tset)
        if p1 is None and with_kj:
            p1, kj = rng.choices(with_kj, k=1)[0], "や"
            lines.append(p1[0] + kj)
            line_morae.append(p1[2] + KIREJI_MORA[kj])
        elif p1 is not None:
            lines.append(p1[0])
            line_morae.append(p1[2])
    if p1 is None:
        raise RuntimeError("corpus exhausted for line 1 (s5)")
    used.add(p1[0])
    cats |= _categories(p1[0])

    # --- line 2: m7 exactly ------------------------------------------------------
    p2 = _pick(rng, _candidates("m7", season, used), cats, 7, tset)
    if p2 is None:
        raise RuntimeError("corpus exhausted for line 2 (m7)")
    used.add(p2[0])
    cats |= _categories(p2[0])
    lines.append(p2[0])
    line_morae.append(p2[2])

    # --- line 3: s5 exactly-5 morae (primary), or m7 as fallback -----------------
    c5 = _candidates("s5", season, used)
    p3 = _pick(rng, c5, cats, 5, tset)
    if p3 is not None and rng.random() < 0.5:
        # A 5-mora phrase may still close the poem with a kireji: drop to its
        # 3-mora stem and append かな/けり/かも (2 morae) -> still exactly 5.
        stem = p3[0][:-2]
        kj = rng.choice(KIREJI_AFTER3)
        if morae(stem + kj) == 5:
            lines.append(stem + kj)
            line_morae.append(5)
            p3 = (stem, p3[1], 3)
    if p3 is not None and len(lines) == 2:
        lines.append(p3[0])
        line_morae.append(5)
    if p3 is None or line_morae[-1] != 5:
        # with a sentence-final kireji (かな/けり/かも, 2 morae) a 3-mora s5
        # phrase closes the poem as a 5-mora line; m7+kireji=9 is never legal
        kj3 = ([c for c in c5 if c[2] + KIREJI_MORA["かな"] == 5] if kireji else [])
        p3 = _pick(rng, kj3, cats, 3, tset) if kj3 else None
        if p3 is not None:
            kj = rng.choice(KIREJI_AFTER3)
            lines.append(p3[0] + kj)
            line_morae.append(p3[2] + KIREJI_MORA[kj])
        else:
            p3 = _pick(rng, _candidates("m7", season, used), cats, 7, tset)
            if p3 is None:
                raise RuntimeError("corpus exhausted for line 3")
            lines.append(p3[0])
            line_morae.append(7)
    used.add(p3[0])

    # --- guarantee a kire (skills/iterate.md quality rule): every haiku must cut
    if kireji and not _has_kire(lines):
        fixed = False
        if line_morae[0] == 5:
            stem = lines[0][:-2]
            if morae(stem + "や") == 5:
                lines[0] = stem + "や"
                fixed = True
        if not fixed and line_morae[-1] == 5:
            stem = lines[-1][:-2]
            kj = rng.choice(KIREJI_AFTER3)
            if morae(stem + kj) == 5:
                lines[-1] = stem + kj
                fixed = True
        if not fixed:
            raise RuntimeError("cannot place a kire with this corpus")

    return {
        "lines": lines,
        "morae": line_morae,
        "season": season,
        "pattern_ok": line_morae == [5, 7, 5],
    }


def format_haiku(h):
    return "\n".join(h["lines"])
