# Skill: iteracja ulepszająca openhaiku

Cel: co godzinę przesunąć repo `openhaiku` (github.com/philvec/openhaiku) do przodu —
generator haiku po polsku w stylu Hitch Haiku (ICEC 2008), z licznikiem sylab.

## Procedura (każda iteracja, dokładnie w tej kolejności)

1. **PLAN** — przeczytaj `README.md` (log iteracji) i `git log --oneline -5`.
   Zdecyduj JEDNO spójne ulepszenie na tę iterację (nie trzy drobne). Wpisz plan do
   dziennika w głowie: co, dlaczego, jak zmierzyć sukces.

2. **RÓB** — zaimplementuj zmianę. Zasady kodu:
   - Python 3, bez ciężkich zależności (stdlib; `uv`/`uvx` docteste jeśli trzeba).
   - Każda zmiana musi przechodzić testy: `python3 -m pytest tests/ -q` albo
     `python3 tests/test_*.py`. Jeśli testów nie ma dla danej części — napisz je.
   - Licznik sylab (`openhaiku/syllables.py`) jest fundamentem: 5-7-5 liczy się nim,
     każdą zmianę w nim waliduj na pełnej liście przypadków z `tests/test_syllables.py`.

3. **SPRAWDŹ** — metryki jakości generatora (gdy już istnieje):
   - wszystkie linie zgadzają się co do sylab z celem 5-7-5,
   - brak powtórzonych słów w jednym haiku (poza przyimkami),
   - output jest konkretny obrazowo (nie abstrakcyjny).

4. **ZAPISZ** — dopisz NOWĄ LINIJKĘ na koniec sekcji „## Iteration log" w `README.md`:
   `- YYYY-MM-DD HH:MM UTC | iteracja N | co zmieniono (1 zdanie) | wynik testów`

5. **COMMIT + PUSH**:
   `git add -A && git commit -m "iter N: <podsumowanie>" && git push origin main`
   (git już skonfigurowany; remote: `origin` = SSH do philvec/openhaiku).

6. **POWIADOMIENIE** — wyślij JEDNĄ krótką wiadomość na kanał grupy Panowie Zające 3.0
   (`signal/group.RG9oU3poS0s3bmpiLy9mU2tHelhRc2xhQVZrK2Zva01jVjdKbnFoeW83UT0=`):
   format: `openhaiku #N: <jedno zdanie o zmianach>`. Nic więcej.

## Kolejność roadmapy (kolejne iteracje)

1. Push obecnego stanu (syllables.py + testy) — iteracja 0/1.
2. `tests/test_syllables.py` — pełna walidacja licznika w repo.
3. `corpus/` — frazy polskie: kigo (pory roku), obrazowe wyrażenia 5- i 7-sylabowe,
   startowe/koncowe frazy z kireji („...", „lecz", „i nagle"). Frazy opatrzone
   liczbą sylab wyliczoną przez syllables.py.
4. `generator.py` — Hitch Haiku: dobór fraz do wzorca 5/7/5 z ważeniem powiązań
   semantycznych (na start: współdzielone kategorie), randomizacja z seedem.
5. CLI: `python3 -m openhaiku` wypisuje haiku; opcje `--seed`, `--count`.
6. Jakość: kara za powtórzenia, wymuszenie kireji między linią 2 a 3, pory roku wg daty.
7. Test metryczny whole-pipeline: 100 wygenerowanych haiku, wszystkie 5-7-5.

## Zasady

- Nigdy nie psuj działającego kodu bez testu to potwierdzającego.
- Jedna iteracja = jeden sensowny krok naprzód + lina w README + push + powiadomienie.
- Jeśli push się nie uda (np. brak dostępu), nadal commituj lokalnie i napisz o tym
  w powiadomieniu zamiast milczeć.
