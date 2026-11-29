"""CLI: ``python3 -m openhaiku [--seed N] [--count K] [--season S]``.

Prints Japanese (kana) haiku, one per block separated by a blank line.
``--season auto`` (default) picks the season from today's date in Poland:
spring = III-V, summer = VI-VIII, autumn = IX-XI, winter = XII-II.
"""

import argparse
import datetime
import random
import sys

from .generator import generate, format_haiku

SEASONS = ("spring", "summer", "autumn", "winter")


def season_from_date(today=None):
    """Calendar season of a date (Northern-Hemisphere, meteorological-by-month)."""
    m = (today or datetime.date.today()).month
    if m in (3, 4, 5):
        return "spring"
    if m in (6, 7, 8):
        return "summer"
    if m in (9, 10, 11):
        return "autumn"
    return "winter"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="openhaiku",
                                 description="Hitch-Haiku-style Japanese haiku generator")
    ap.add_argument("--seed", type=int, default=None, help="random seed (deterministic output)")
    ap.add_argument("--count", type=int, default=1, help="number of haiku to print")
    ap.add_argument("--season", choices=("auto",) + SEASONS, default="auto",
                    help="kigo season; auto = from today's date")
    ap.add_argument("--topic", default=None,
                    help="bias phrases toward a topic (see corpus_ja.TOPICS)")
    ap.add_argument("--theme", default=None,
                    help="semantic topic key or alias (cisza, miasto, dziecko, "
                    "przemijanie, ...) resolved to a --topic; needs --llm")
    ap.add_argument("--llm", action="store_true",
                    help="use the three-stage LLM pipeline (ROADMAP #10): "
                         "LLM candidates -> rule filter -> LLM judge")
    ap.add_argument("--no-llm", dest="no_llm", action="store_true",
                    help="run the pipeline but pick stage 3 deterministically "
                         "(score-based tie-break, no judge model call)")
    args = ap.parse_args(argv)

    if args.count < 1:
        ap.error("--count must be >= 1")
    topic = args.topic
    if args.theme is not None:
        from .corpus_ja import resolve_topic

        if not args.llm:
            ap.error("--theme needs --llm (the corpus generator takes --topic)")
        canon = resolve_topic(args.theme)
        if canon is None:
            ap.error(f"unknown theme: {args.theme}")
        topic = canon or args.theme

    if args.no_llm and not args.llm:
        ap.error("--no-llm needs --llm (it only changes the pipeline's stage 3)")

    season = None if args.season == "auto" else args.season
    rng_seed = args.seed
    out = []
    for i in range(args.count):
        # with a fixed seed, derive per-poem seeds so --count K is reproducible
        s = None if rng_seed is None else rng_seed + i
        if args.llm:
            from .pipeline import generate_llm
            r = generate_llm(topic=topic, season=season, seed=s,
                             judge_llm=not args.no_llm)
            if r["lines"] is None:
                # pipeline found nothing valid -> fall back to the corpus
                h = generate(seed=s, season=season, topic=topic)
                out.append(format_haiku(h))
            else:
                out.append("\n".join(r["lines"]))
        else:
            h = generate(seed=s, season=season, topic=topic)
            out.append(format_haiku(h))
    print("\n\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
