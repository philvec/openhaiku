"""Tests for the CLI (python3 -m openhaiku)."""
import datetime
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from openhaiku.__main__ import season_from_date  # noqa: E402

failures = 0


def check(name, cond):
    global failures
    if not cond:
        failures += 1
        print("FAIL", name)


def run_cli(*args):
    r = subprocess.run([sys.executable, "-m", "openhaiku"] + list(args),
                       cwd=ROOT, capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr


# --- season_from_date ----------------------------------------------------------
check("spring", season_from_date(datetime.date(2026, 4, 10)) == "spring")
check("summer", season_from_date(datetime.date(2026, 7, 1)) == "summer")
check("autumn", season_from_date(datetime.date(2026, 10, 3)) == "autumn")
check("winter-jan", season_from_date(datetime.date(2026, 1, 20)) == "winter")
check("winter-dec", season_from_date(datetime.date(2026, 12, 31)) == "winter")

# --- CLI basics -----------------------------------------------------------------
rc, out, err = run_cli("--seed", "42")
check("rc=0", rc == 0)
check("one poem = 3 lines", len(out.splitlines()) == 3)

rc, out2, _ = run_cli("--seed", "42")
check("deterministic across processes", out == out2)

rc, out3, _ = run_cli("--seed", "7", "--count", "3")
check("count=3 -> 9 lines", len([l for l in out3.splitlines() if l.strip()]) == 9)
check("count poems differ", len({tuple(p.splitlines()) for p in out3.split("\n\n")}) == 3)

rc, _, err = run_cli("--seed", "1", "--season", "summer")
check("season accepted", rc == 0)

rc, _, err = run_cli("--count", "0")
check("count=0 rejected", rc != 0)

# --- every printed line matches the mora pattern --------------------------------
sys.path.insert(0, ROOT)
from openhaiku.mora import morae  # noqa: E402

rc, out4, _ = run_cli("--seed", "3", "--count", "5")
for i, poem in enumerate(out4.split("\n\n")):
    ms = [morae(l) for l in poem.splitlines()]
    check(f"poem {i} is 5-7-5 ({ms})", ms == [5, 7, 5])

# --- --llm flag uses the pipeline (monkeypatched via env-less subprocess not
# possible here, so import main and patch the module attribute directly) ------
from openhaiku import pipeline as _pl  # noqa: E402
from openhaiku.__main__ import main as _main  # noqa: E402

_orig_llm = _pl.generate_llm
_calls = []


def _fake(topic=None, season=None, seed=None, **kw):
    _calls.append((topic, season, seed))
    return {"lines": ["しずけさや", "こがねのしたに", "あきのかぜ"],
            "morae": [5, 7, 5]}


_pl.generate_llm = _fake
try:
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = _main(["--llm", "--topic", "cisza", "--season", "autumn",
                    "--seed", "9"])
    check("llm rc=0", rc == 0)
    check("llm pipeline called with topic/season/seed",
          _calls == [("cisza", "autumn", 9)])
    check("llm output is the pipeline poem",
          buf.getvalue().strip() == "しずけさや\nこがねのしたに\nあきのかぜ")

    # fallback: pipeline finds nothing -> corpus poem, still 5-7-5
    _pl.generate_llm = lambda **kw: {"lines": None, "morae": None}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = _main(["--llm", "--seed", "3", "--season", "winter"])
    check("llm fallback rc=0", rc == 0)
    ms = [morae(l) for l in buf.getvalue().strip().splitlines()]
    check("llm fallback corpus poem is 5-7-5", ms == [5, 7, 5])
finally:
    _pl.generate_llm = _orig_llm

print("failures:", failures)
sys.exit(1 if failures else 0)


def test_cli_theme_unknown_errors():
    r = subprocess.run(
        [sys.executable, "-m", "openhaiku", "--llm", "--theme", "blablaglupe",
         "--count", "1"],
        capture_output=True, text=True, timeout=180,
    )
    assert r.returncode != 0
    assert "unknown theme" in (r.stderr + r.stdout).lower()


def test_cli_theme_needs_llm():
    r = subprocess.run(
        [sys.executable, "-m", "openhaiku", "--theme", "cisza", "--count", "1"],
        capture_output=True, text=True, timeout=180,
    )
    assert r.returncode != 0
    assert "--theme" in (r.stderr + r.stdout)
