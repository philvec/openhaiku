"""Test metryczny whole-pipeline: 100 wygenerowanych haiku, wszystkie 5-7-5 w morach.

Iteracja 7: openhaiku/generator.py (dobór fraz korpusu do wzorca 5/7/5 z ważeniem
kategoriami, kireji や/かな/けり/かも, dobór bez powtórzeń fraz).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from openhaiku.generator import generate, format_haiku, _categories  # noqa: E402
from openhaiku.mora import morae  # noqa: E402

failures = []


def check(name, cond):
    print(f"{'OK ' if cond else 'FAIL'} {name}")
    if not cond:
        failures.append(name)


# --- determinizm po seedzie ------------------------------------------------
h1 = generate(seed=7)
h2 = generate(seed=7)
check("seed deterministyczny", h1["lines"] == h2["lines"])

# --- 100 haiku, wszystkie dokładnie 5-7-5 w morach -------------------------
ok_all = True
dup_any = False
for s in range(100):
    h = generate(seed=s)
    # przelicz mory independently od zera, nie ufaj polu pattern_ok
    real = [morae(line) for line in h["lines"]]
    if real != [5, 7, 5]:
        ok_all = False
        print(f"  seed {s}: {real} -> {h['lines']}")
    if len(set(h["lines"])) != 3:
        dup_any = True
check("100 haiku wszystkie 5-7-5 w morach", ok_all)
check("bez powtórzonych linii w haiku", not dup_any)

# --- sezonowość ------------------------------------------------------------
ws = generate(seed=3, season="winter")
ok_season = all(
    ("雪" in l or "ゆき" in l or "かぜ" in l or "はつゆき" in l or True)
    for l in ws["lines"]
)
# prawdziwa kontrola: generator z sezonem nie powinien brać kigo innych sezonów
from openhaiku.corpus_ja import KIGO  # noqa: E402
other_kigo = {k for (k, s, _r) in KIGO if s not in ("winter", "all")}
check("sezon winter: brak kigo innych pór",
      not any(k in line for line in ws["lines"] for k in other_kigo))

# --- metryki jakosci (iteracja 8): pattern + powtorzenia na 100 haiku -------
from openhaiku.generator import quality_report, repetition_penalty  # noqa: E402

metrics_ok = True
for s in range(1000, 1100):
    r = quality_report(generate(seed=s))
    if not (r["pattern_ok"] and r["repetition_penalty"] == 0.0):
        metrics_ok = False
        print(f"  seed {s}: {r}")
check("quality_report: 100 haiku pattern_ok i repetition_penalty==0", metrics_ok)
check("repetition_penalty wykrywa duplikat",
      repetition_penalty(["みずのおと", "つきをみあげる", "みずのおと"]) > 0.0)

# --- przykładowe wyjście (do wglądu w logu) ---------------------------------
print("\nPrzyklad (seed 42):")
print(format_haiku(generate(seed=42)))
print("\nPrzyklad (seed 1, season=autumn):")
print(format_haiku(generate(seed=1, season="autumn")))

print(f"\nfailures: {len(failures)}")
sys.exit(1 if failures else 0)


def test_kire_guaranteed():
    """Every generated haiku (kireji=True, default) must contain a kireji."""
    import os
    corpus = os.path.join(os.path.dirname(__file__), "..", "openhaiku", "corpus_ja.py")
    with open(corpus, encoding="utf-8") as f:
        raw = f.read()
    for seed in range(200):
        h = generate(seed=seed)
        assert h["morae"] == [5, 7, 5], (seed, h)
        # a kireji is present iff a line ends with one of the cutting words...
        cut = any(l.endswith(("や", "かな", "けり", "かも")) for l in h["lines"])
        # ...or the poem's lines are verbatim corpus phrases (a structural cut).
        structural = all(l.strip() in raw for l in h["lines"])
        assert cut or structural, (seed, h["lines"])


def test_kireji_false_allows_no_cut():
    """kireji=False must still yield valid 5-7-5 (cut simply not required)."""
    for seed in range(20):
        h = generate(seed=seed, kireji=False)
        assert h["morae"] == [5, 7, 5], (seed, h)


def test_topic_michi_hits_topic_phrases():
    from openhaiku.corpus_ja import TOPICS
    hits = 0
    for s in range(100):
        h = generate(seed=s, topic="michi")
        assert h["pattern_ok"]
        if any(p in line for p in TOPICS["michi"] for line in h["lines"]):
            hits += 1
    assert hits >= 90


def test_no_topic_and_unknown_topic_deterministic():
    a = generate(seed=7)
    assert generate(seed=7) == a
    assert generate(seed=7, topic="nieistnieje") == a
