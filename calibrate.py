"""Calibrate score() weights on a pool of generated candidates (ROADMAP #7).

Pool: for seeds 0..29 x topics (koto, silence, city) x seasons (spring, summer):
generate corpus haiku + augment with kanji variants. Heuristic reference label
per candidate: kireji_preferred*2 + distinct kigo>1 + kanji + no-repeated-kana
(a weighted sum of the SAME features the old hand-picked weights used). Grid
search over a small weight space maximises Spearman rank agreement between
score() and the reference label; result is frozen into score_weights.py.
"""
import itertools
import json

from openhaiku.corpus_ja import KIGO, KIREJI
from openhaiku.generator import generate
from openhaiku.pipeline import _PREFERRED_KIREJI, _has_kanji


def features(candidate, season):
    lines = [l.strip() for l in candidate if l.strip()]
    joined = "".join(lines)
    f = {}
    f["kireji_pref"] = int(any(
        lines[0].endswith(kj) or lines[-1].endswith(kj)
        for kj in _PREFERRED_KIREJI))
    f["kireji_other"] = int(not f["kireji_pref"] and any(
        l.endswith(kj) for l in (lines[0], lines[-1]) for kj, _d in KIREJI))
    f["season_kigo"] = int(season is not None and any(
        k in joined for k, se, _r in KIGO if se == season or se == "all"))
    f["multi_kigo"] = int(len({k for k, _se, _r in KIGO if k in joined}) > 1)
    f["kanji"] = int(_has_kanji(joined))
    f["unique_kana"] = int(len(set(joined)) == len(joined))
    return f


def build_pool():
    pool = []  # (features, reference_label)
    REF = {"kireji_pref": 2, "kireji_other": 1, "season_kigo": 1,
           "multi_kigo": 1, "kanji": 2, "unique_kana": 1}
    for seed in range(30):
        for topic in ("koto", "silence", "city"):
            for season in ("spring", "summer"):
                h = generate(seed=seed, season=season, topic=topic)
                lines = list(h["lines"])
                f = features(lines, season)
                ref = sum(REF[k] * f[k] for k in REF)
                pool.append((f, ref))
    return pool


def spearman(a, b):
    def ranks(x):
        order = sorted(range(len(x)), key=lambda i: x[i])
        r = [0.0] * len(x)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1
            for k in order[i:j + 1]:
                r[k] = avg
            i = j + 1
        return r

    ra, rb = ranks(a), ranks(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((ra[i] - ma) * (rb[i] - mb) for i in range(n))
    va = sum((r - ma) ** 2 for r in ra)
    vb = sum((r - mb) ** 2 for r in rb)
    return cov / ((va * vb) ** 0.5) if va and vb else 0.0


def main():
    pool = build_pool()
    keys = ["kireji_pref", "kireji_other", "season_kigo", "multi_kigo",
            "kanji", "unique_kana"]
    grids = {"kireji_pref": [1, 2, 3], "kireji_other": [0, 1],
             "season_kigo": [0, 1, 2], "multi_kigo": [1, 2],
             "kanji": [0, 1, 2, 3], "unique_kana": [0, 1]}
    best = None
    ref = [r for _f, r in pool]
    for combo in itertools.product(*(grids[k] for k in keys)):
        w = dict(zip(keys, combo))
        got = [sum(w[k] * f[k] for k in keys) for f, _r in pool]
        rho = spearman(got, ref)
        if best is None or rho > best[0]:
            best = (rho, w)
    print(json.dumps({"n": len(pool), "rho": round(best[0], 4),
                      "weights": best[1]}))


if __name__ == "__main__":
    main()
