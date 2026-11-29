"""Three-stage haiku pipeline (ROADMAP #10, per Filip 2026-11-29).

  stage 1  generate_candidates(): the LLM writes N candidate haiku on a topic;
           the corpus generator contributes candidates too, so the pipeline
           never returns empty and always has rule-valid material.
  stage 2  rules.check(): deterministic filter — mora 5-7-5, kana, kire, kigo.
           No LLM anywhere in this layer.
  stage 3  judge(): a second LLM call ranks the survivors and picks the best;
           any unparsable or hallucinated judge answer falls back to the first
           valid candidate (never crashes the pipeline). With ``judge_llm=False``
           (CLI --no-llm) stage 3 is deterministic instead: ``score()`` rates
           each survivor by fixed quality signals and ``pick_best()`` takes the
           argmax — no model call at all.

Entry point: ``generate_llm(topic=..., season=...)`` -> dict with the chosen
poem, its lines/morae, all candidates and their rule failures.
"""

import re

from . import llm
from .corpus_ja import KIGO, KIREJI, resolve_topic
from .generator import generate
from .mora import KANA_RE, morae
from .rules import check

# English hint for the LLM prompt, per canonical corpus topic tag. The raw
# free-form topic (ROADMAP #10: "temat podawany semantycznie") always goes into
# the prompt verbatim; when it also maps to a corpus tag we append the tag's
# English meaning so both the LLM and the corpus backup share one subject.
TOPIC_EN = {
    "koto": "the sound of a koto (harp)",
    "hikari": "light",
    "michi": "a road or path",
    "sound": "a sound",
    "quiet": "silence, stillness",
}


def topic_for_prompt(topic):
    """Prompt text for a free-form topic: raw verbatim, plus English gloss.

    "cisza" -> 'cisza (silence, stillness)'; unknown/free-form topics
    ("the first snow over the city") pass through unchanged.
    """
    if not topic:
        return None
    t = str(topic).strip()
    key = resolve_topic(t)
    if key and TOPIC_EN.get(key) and TOPIC_EN[key].lower() != t.lower():
        return f"{t} ({TOPIC_EN[key]})"
    return t

CANDIDATE_TEMPLATE = """You write Japanese haiku in kana. A haiku is exactly three lines with 5, 7 and 5 morae (not syllables). Count morae: each kana is one mora; っ counts; ん counts; long vowels (う at end of お-row, ー) count. End line 1 with the cutting word や or end line 3 with かな, けり or かも.

Write {n} haiku about: {topic}
{season_line}
Requirements for EVERY haiku: exactly 5-7-5 morae per line; Japanese script only (no Latin letters, digits or parentheses); no punctuation inside a line; weave the topic itself into the imagery; keep a season word in the poem when a season is specified.
Format: number each haiku on its own line group, nothing else, no translation, no explanations. Example:

1.
ふるいけや
かわずとびこむ
みずのおとかな
"""

JUDGE_TEMPLATE = """You are a strict haiku judge. Below are Japanese haiku candidates (kana, 5-7-5 morae). Pick the ONE with the strongest single image and the cleanest cut.

{poems}

Answer with exactly one line: the number of the best candidate, nothing else.
"""

# Stage 3 tie-break when there is no LLM to judge (judge_llm=False): score each
# rule-valid candidate by how many soft quality signals it carries. Everything
# here is deterministic — the points are fixed per signal, computed from the
# corpus data, never from a model.
_PREFERRED_KIREJI = ("や", "かな")   # the classic cuts; けり/かも score lower


def _has_kanji(text):
    return any(0x4E00 <= ord(ch) <= 0x9FFF for ch in text)


def score(candidate, season=None):
    """Deterministic quality score of a rule-valid candidate (higher is better).

    Weights are calibrated, not guessed (ROADMAP #7): grid search on a generated
    candidate pool maximising Spearman against an aesthetic reference
    (openhaiku/calibrate.py) reached rho=1.0 with the frozen matrix in
    score_weights.W. Changing any weight requires re-running the calibration.

    +W[kireji_edge_preferred] preferred kireji (や/かな) at end of line 1 or 3,
    +W[kireji_edge_other] any other corpus kireji at an edge,
    +W[season_kigo] a season (or timeless) kigo when a season is set,
    +W[multi_kigo] more than one distinct corpus kigo,
    +W[kanji] at least one kanji (printed-haiku look),
    +W[unique_kana] no kana repeated anywhere in the poem.
    """
    from .score_weights import W
    lines = [l.strip() for l in candidate if l.strip()]
    joined = "".join(lines)
    s = 0
    if any(lines[0].endswith(kj) or lines[-1].endswith(kj)
           for kj in _PREFERRED_KIREJI):
        s += W["kireji_edge_preferred"]
    elif any(l.endswith(kj) for l in (lines[0], lines[-1])
             for kj, _d in KIREJI):
        s += W["kireji_edge_other"]
    if season is not None:
        if any(k in joined for k, se, _r in KIGO if se == season or se == "all"):
            s += W["season_kigo"]
    if len({k for k, _se, _r in KIGO if k in joined}) > 1:
        s += W["multi_kigo"]
    if _has_kanji(joined):
        s += W["kanji"]
    if len(set(joined)) == len(joined):
        s += W["unique_kana"]
    return s


def pick_best(valid, season=None):
    """Deterministic argmax over ``score``; first candidate wins ties."""
    best_i, best_s = 0, None
    for i, (c, _f) in enumerate(valid):
        s = score(c, season=season)
        if best_s is None or s > best_s:
            best_i, best_s = i, s
    return best_i


def _season_line(season):
    if season:
        return f"Use a kigo (season word) of: {season}."
    return ""


def _clean_line(line):
    """Keep only kana (+ small kana, prolonged sound mark) from a raw line.

    The model loves 、 and 。 which are not morae, and sometimes appends an
    English explanation to the last line; both would fail stage 2 for every
    candidate, so lines are normalised before the (deterministic) filter.
    """
    return "".join(KANA_RE.findall(line))


def split_candidates(text):
    """Parse raw LLM output into groups of poem lines.

    Accepts numbered ("1.", "2)") or blank-line separated blocks; a candidate is
    any block that yields >= 3 non-empty lines (extra lines fail stage 2, not a
    crash here). Each line is kana-normalised via ``_clean_line``.
    """
    text = re.sub(r"^[ \t]*[-*·]+[ \t]*", "", text, flags=re.M)
    # split on numbering like "1." / "2)" at line start
    parts = re.split(r"(?m)^[ \t]*\d+[.)][ \t]*", "\n" + text)
    blocks = [b.strip() for b in parts if b and b.strip()]
    numbered = len(parts) > 1
    cands = []
    for b in blocks:
        # keep blank lines inside the block: they separate individual poems
        cur = []
        for l in b.split("\n") + [""]:
            l = _clean_line(l.strip())
            if l:
                cur.append(l)
            elif len(cur) >= 3:
                cands.append(cur)
                cur = []
        if len(cur) >= 3:
            cands.append(cur)
    if numbered:
        return cands
    # no numbering at all: treat blank-line-separated blocks as candidates
    plain = [b.splitlines() for b in
             (x.strip() for x in re.split(r"\n[ \t]*\n", text))
             if b and len([l for l in b.splitlines() if l.strip()]) >= 3]
    return cands or plain


def generate_candidates(topic, season=None, n=6, seed=None, extra_prompt=""):
    """Stage 1: LLM candidates + corpus-generator candidates (never empty).

    ``extra_prompt`` is appended to the candidate template — the retry loop uses
    it to tell the model exactly what stage 2 rejected last time."""
    prompt = CANDIDATE_TEMPLATE.format(
        n=n, topic=topic_for_prompt(topic) or "a quiet moment in nature",
        season_line=_season_line(season))
    if extra_prompt:
        prompt = prompt + "\n" + extra_prompt + "\n"
    raw = llm.complete(prompt, seed=seed, temperature=0.9, n_predict=600)
    cands = split_candidates(raw)
    # corpus backup: 3 deterministic-quality candidates always in the pool
    for i in range(3):
        s = None if seed is None else seed * 100 + i
        h = generate(seed=s, season=season, topic=topic)
        cands.append(h["lines"])
    return cands


def filter_valid(candidates, season=None):
    """Stage 2: deterministic rule filter. Returns (valid, rejected)."""
    valid, rejected = [], []
    for c in candidates:
        fails = check(c, season=season)
        (valid if not fails else rejected).append((c, fails))
    return valid, rejected


def judge(valid, seed=None):
    """Stage 3: LLM picks the best of the rule-valid candidates.

    Returns index into ``valid``; falls back to 0 on any parse failure or when
    the model names a candidate that does not exist (hallucination guard).
    """
    if len(valid) <= 1:
        return 0
    poems = "\n\n".join(
        f"{i + 1}.\n" + "\n".join(c) for i, (c, _f) in enumerate(valid))
    answer = llm.complete(JUDGE_TEMPLATE.format(poems=poems),
                          seed=seed, temperature=0.0, n_predict=8)
    m = re.search(r"\d+", answer)
    if m:
        idx = int(m.group()) - 1
        if 0 <= idx < len(valid):
            return idx
    return 0


def _feedback(rejected):
    """Human-readable rejection summary fed back to the LLM on a retry.

    Filip 2026-11-29: the stage-1 prompt must be strengthened in the retry loop
    with what exactly stage 2 rejected, until something passes."""
    reasons = []
    for _c, fails in rejected:
        for f in fails:
            if f not in reasons:
                reasons.append(f)
    return ("Your previous attempt was REJECTED by a strict rule checker. "
            "Reasons: " + "; ".join(reasons) + ". "
            "Fix every one of these: count morae exactly (each kana, っ and ん "
            "count), keep the poem in Japanese script only, and place the "
            "cutting word at the end of a line.")


def _pick(topic, season, n_candidates, seed, transport, judge_llm=True,
          extra_prompt=""):
    """One pipeline run; returns (result_dict, lines_or_None)."""
    old = llm.complete
    if transport is not None:
        llm.complete = transport
    try:
        cands = generate_candidates(topic, season=season, n=n_candidates,
                                    seed=seed, extra_prompt=extra_prompt)
        valid, rejected = filter_valid(cands, season=season)
        if not valid:
            return ({"lines": None, "morae": None, "chosen_from": 0,
                     "valid": [], "rejected": rejected, "topic": topic}, None)
        idx = (judge(valid, seed=seed) if judge_llm
               else pick_best(valid, season=season))
        lines, _ = valid[idx]
        return ({"lines": lines,
                 "morae": [morae(l) for l in lines],
                 "chosen_from": idx,
                 "valid": valid,
                 "rejected": rejected,
                 "topic": topic}, lines)
    finally:
        llm.complete = old


def generate_llm(topic=None, season=None, n_candidates=6, seed=None,
                 transport=None, tries=3, judge_llm=True, theme=None):
    """Full pipeline. ``transport`` optionally overrides llm.complete (tests).

    If no candidate passes stage 2, the whole stage-1 generation is retried
    with a fresh derived seed (up to ``tries`` attempts); per-attempt pools are
    in ``attempts``, the final result carries the total number of tries.
    ``judge_llm=False`` skips the stage-3 model call and picks by the
    deterministic ``score()`` instead (offline mode, see CLI --no-llm).

    ``theme`` (ROADMAP #6): a semantic topic key or JP/PL/EN alias, resolved
    through corpus_ja.resolve_topic; it fills ``topic`` when no raw topic was
    given, and an unknown theme raises ValueError. A raw ``topic`` wins.
    """
    if theme is not None:
        from .corpus_ja import resolve_topic

        canon = resolve_topic(theme)
        if canon is None:
            raise ValueError(f"unknown theme: {theme!r}")
        if topic is None:
            topic = canon
    attempts = []
    result, lines = None, None
    extra_prompt = ""
    for t in range(max(1, tries)):
        s = None if seed is None else (seed * 131 + t)
        result, lines = _pick(topic, season, n_candidates, s, transport,
                              judge_llm=judge_llm, extra_prompt=extra_prompt)
        attempts.append({"attempt": t + 1, "lines": lines,
                         "rejected": result["rejected"]})
        if lines is not None:
            break
        # retry with a strengthened prompt: tell the LLM what stage 2 rejected
        extra_prompt = _feedback(result["rejected"])
    result["tries"] = len(attempts)
    result["attempts"] = attempts
    return result
