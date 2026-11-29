# openhaiku

Haiku generator in the style of **Hitch Haiku** (ICEC 2008, Hitch & Morin).

**Language of generated haiku: JAPANESE** (kana + kanji), exactly as in Hitch Haiku.
Not Polish — the Polish module `openhaiku/syllables.py` is a test/demo counter for
Polish text only; the metric unit for Japanese output is the **mora** (`mora.py`, to come).

Iterative project driven by `skills/iterate.md` (one improvement per hour).

## Iteration log

- 2026-11-28 13:05 UTC | iteracja 1 | Polish syllable counter, iterate skill, README; pushed to main | counter OK on sample words
- 2026-11-28 13:18 UTC | iteracja 1b | Corrected the goal: generator outputs **Japanese** haiku (Hitch Haiku), not Polish; skill now specifies a mora counter (`mora.py`) and a Japanese kana corpus with kigo/kireji, roadmap renumbered | no code change yet, tests unaffected
- 2026-11-28 13:2x UTC | iteracja 2 | licznik sylab: hiatus (i-de-a, kwi-no-a), i miekkoszace = wlasna sylaba (mi-ly); pelny zestaw testow tests/test_syllables.py (28 slow) przechodzi
- 2026-11-28 14:05 UTC | iteracja 3 | `openhaiku/mora.py` — licznik mor japonskich (yon, sokuon, mora nosowa, wydluenia, znaki powtorzenia; kanji/interpunkcja pomijane) + testy tests/test_mora.py w tym Basho 5-7-5 | wszystkie testy przechodza
- 2026-11-28 15:10 UTC | iteracja 4 | openhaiku/corpus_ja.py — korpus japoński: kigo + frazy kanowe ze slotami s5/m7 liczonymi przez mora.py, kireji (や/かな/けり/かも) + testy tests/test_corpus_ja.py | wszystkie testy przechodzą
- 2026-11-28 16:05 UTC | iteracja 5 | ROADMAP.md — lista przyszłych iteracji (korpus EN, kireji w generacji, tematy semantyczne, layout pionowy JP, metryki jakości, testy fallbacku EN), pozycje zrobione oznaczone numerem iteracji | plik przejrzysty, czeka na kolejna iteracje
- 2026-11-28 17:15 UTC | iteracja 6 | openhaiku/syllables_en.py — angielski licznik sylab (fallback, bez regul polskich): grupy samogloskowe + wyjatek -e/-ed/-es/-le, alias count_stress; testy tests/test_syllables_en.py w tym test izolacji od modulu PL | 12/12 OK; reszta suite failures 0
- 2026-11-28 18:10 UTC | iteracja 7 | openhaiku/generator.py — generator Hitch Haiku: laczenie fraz korpusu w wiersze 5/7/5 liczone w morach (kireji や po l.1, kana/keri/kamo na koncu, wazenie kategoriami semantycznymi, bez powtorzen); naprawka line3 (primary s5 exact-5); tests/test_generator.py: 100 haiku wzorca, determinizm seedem, sezonowosc | wszystkie testy OK
- 2026-11-28 19:10 UTC | iteracja 8 | korpus JP naprawiony (wpisy o złej liczbie mor usunięte/sprostowane, weryfikacja mora.py) + metryki jakości generatora: repetition_penalty i quality_report (wzorzec, powtórzenia, konkretność), testowane na 100 haiku | wszystkie testy OK
- 2026-11-28 20:05 UTC | iteracja 9 | ROADMAP: uściślenie statusów (kireji #7 częściowo, metryki #8 częściowo); zdefiniowane kolejne kroki: gwarantowany kire w każdym haiku + rōmaji/kanji w outputcie | testy bez zmian, wszystkie OK
- 2026-11-28 23:05 UTC | iteracja 11 | gwarantowany kire w każdym haiku (kireji lub cięcie strukturalne, asercja na 200 seedach) + poprawka testu Bashō (ふるいけや = pełne 5 mór) i odporność pattern() na znaki konca linii | wszystkie testy OK (mora/generator/cli/syllables failures 0)
- 2026-11-29 01:15 UTC | iteracja 12 | funkcja tematu: generate(topic=...) i --topic w CLI (TOPICS w korpusie, TOPIC_BONUS=20 - frazy tematu w ~90+% haiku), testy trafiań i determinizmu | pełna suite OK

| 14 | TOPIC_SYNONYMS + resolve_topic() in topics.py: synonym sets (morning/dawn/daybreak, night/midnight/darkness, home/hearth, sea/ocean/wave, snow/winter, spring, cat/kitten/feline, silence/quiet/stillness, love/heart, rain/storm/thunder, mountain/peak, time/hourglass) resolve to the closest canonical topic before pick_topic(); 3 new tests in tests/test_topics.py (resolution, targets exist, unknown→None); pipeline picks via resolved key; test_pipeline green |
