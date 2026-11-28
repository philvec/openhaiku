# ROADMAP — next iterations

Pick the first unchecked item at every hourly iteration (`skills/iterate.md`).

| # | Task | Why | Status |
|---|------|-----|--------|
| 1 | Polish corpus: kigo-style word pools per season, adjective/adverb/noun classes for 5- and 7-syllable slots | generator needs material that is not hardcoded templates | done (#2) |
| 2 | `analyze.py`: line → syllables + class breakdown; CLI `openhaiku analyze "..."` | verification of any poem, incl. external ones | done (#2) |
| 3 | English corpus: word pools with stress-based counts for 5/7/5 + fallback analyzer (no Polish suffix rules!) | the EN module is currently a stub — real generator needs material | done (#6, analyzer; corpus pools next) |
| — | Japanese generator assembling corpus phrases into 5-7-5 mora lines (Hitch-style matching) | points at #4/#6 | done (#7) |
| — | CLI `python3 -m openhaiku` z --seed/--count/--season (auto z daty) | wygodny dostęp do generatora | done (#10) |
| 4 | Japanese corpus: kana kigo per season with mora counts, `kireji` set (や/かな/けり) | the JP module uses romaji only; proper haiku is written in kana | done (#4) |
| 5 | Kireji cutting point in generation: place a cut word/punctuation after line 1 or 2 (a haiku needs a *kire*, not just 5-7-5) | quality gap vs. tradition | part done (#7: や po l.1, かな/けり/かも na końcu — nie gwarantowane w każdym haiku) |
| 6 | Semantic themes beyond season (silence, transience, city, childhood): pools + theme param in `generate()` | richer prompts than season alone | next |
| 7 | Output format: vertical Japanese layout option; romaji transliteration alongside kana | presentation parity with printed haiku | next — w tym samym kroku: kanji w korpusie (kana+kanji jak w Hitch) i pełna rōmaji (kun-readings, nie hepburn od kana) |
| 8 | Metrics module: syllable-drift rate of generated poems, kigo coverage per season, repetition rate across runs | quality tracking between iterations | part done (#8: pattern_ok, repetition_penalty, concrete_share in `quality_report()`) |
| 9 | Tests for the EN stub fallback (it must not apply Polish suffix rules to English words) | prevent a silent regression when EN lands | done (#6) |
