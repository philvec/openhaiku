# iter 23 (ROADMAP #7): kanji mix + vertical layout

Warstwa prezentacji (`openhaiku/kanji.py`, `--mixed`, `--vertical` w CLI).
Morae ZAWSZE z czytanek kana — `reading_lines()` przywraca kane przed liczeniem.

## Testy
- `tests/test_kanji.py`: mapping, stabilnosc morae po zamianie, idempotentnosc,
  brak kanji w trybie domyslnym, CLI --mixed/--vertical.
