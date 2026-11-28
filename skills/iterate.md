# Skill: iteracja ulepszająca openhaiku

Cel: co godzinę przesunąć repo `openhaiku` (github.com/philvec/openhaiku) do przodu —
generator haiku po japońsku w stylu Hitch Haiku (ICEC 2008), z licznikiem mora.
Język wyjścia: JAPONSKI (kana + kanji), nigdy polski — patrz Hitch Haiku.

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
   - **Język generowanego haiku: JAPONSKI** (kana + kanji), tak jak w Hitch Haiku.
     Polski licznik sylab służy wyłącznie do polskich testów jednostkowych i ewentualnych
     wersji przeniesionych; wzorzec 5-7-5 w japońskim liczy się w **morach** — dlatego
     potrzebny jest `openhaiku/mora.py` (kolejność iteracji: mora.py + jego testy,
     PRZED budową korpusu).

3. **SPRAWDŹ** — metryki jakości generatora (gdy już istnieje):
   - wszystkie linie zgadzają się co do sylab z celem 5-7-5,
   - brak powtórzonych słów w jednym haiku (poza przyimkami),
   - output jest konkretny obrazowo (nie abstrakcyjny).

4. **ZAPISZ** — dopisz NOWĄ LINIJKĘ na koniec sekcji „## Iteration log" w `README.md`:
   `- YYYY-MM-DD HH:MM UTC | iteracja N | co zmieniono (1 zdanie) | wynik testów`

5. **COMMIT + PUSH**:
   `git add -A && git commit -m "iter N: <podsumowanie>" && git push origin main`
   (remote: `origin` = SSH do philvec/openhaiku).

   **Uwaga o środowisku:** kontener bywa restartowany i traci `/usr/bin/ssh` oraz
   `~/.ssh`. Przed pushem zawsze:
   1. `which ssh || (apt-get update && apt-get install -y openssh-client)`
   2. Klucz deploy leży w repo (nie w ~/.ssh): `openhaiku/.secrets/deploy_key`
      (plik gitignore'owany, przeżywa restart kontenera). Ustawienie `core.sshCommand`
      wskazuje go; jeśli zniknęło: `git config core.sshCommand "ssh -i $PWD/.secrets/deploy_key -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"`
   3. Push i WERYFIKACJA: `git ls-remote origin main` musi zwrócić ten sam hash co
      `git log -1 --format=%H`. Bez tej weryfikacji nie zgłaszaj sukcesu.

6. **POWIADOMIENIE** — wyślij JEDNĄ krótką wiadomość na kanał grupy Panowie Zające 3.0
   (`signal/group.RG9oU3poS0s3bmpiLy9mU2tHelhRc2xhQVZrK2Zva01jVjdKbnFoeW83UT0=`):
   format: `openhaiku #N: <jedno zdanie o zmianach>`. Nic więcej.

   **RAPORT TYLKO RAZ (twarda zasada, potwierdzona plikiem — nie tylko w głowie):**
   - Przed pracą sprawdź DONE: `cat .last_reported 2>/dev/null` (plik w katalogu repo).
     Jeśli zawiera numer iteracji N, to #N jest już zgłoszone i NIE wolno wysyłać
     żadnej wiadomości o #N.
   - Wysyłając raport jako JEDYNE narzędzie w turze, ZARAZ POTEM (następne wywołanie
     w tej samej turze) zapis DONE: `echo N > .last_reported` i dopisz linię do README.
   - **BEZWZGLĘDNY ZAKAZ `defer_turn` w tym workflow.** Nie planuj dokańczania iteracji
     ani raportów follow-up. Jeśli tura utnie się limitem tooli przed wysyłką — nie
     wysyłaj nic; kolejna godzinowa iteracja doniesie stan. (Podwójne raporty #6 i #7
     wzięły się dokładnie z takich doki.)
   - Równoległe tury tej samej iteracji (np. wznowiona po ucięciu): jeśli druga tura
     widzi plik DONE dla N, kończy bez żadnego `send_message`.

## Kolejność roadmapy (kolejne iteracje)

1. Push obecnego stanu (syllables.py + testy) — iteracja 0/1.
2. `tests/test_syllables.py` — pełna walidacja licznika w repo.
3. `openhaiku/mora.py` — licznik **mor** dla japonezy (kana + kanji w odczytach kana,
   liczy: mora bazowe, poszerzone yōon (`ゃゅょ`), geminaty (`っ`), morę nosową (`ん`),
   wydłużenia (`ー`); znaki przestankowe i interpunkcja się nie liczą) + pełne testy.
4. `corpus/` — frazy **japońskie** (kana): kigo (pory roku, 季語), obrazowe wyrażenia
   5- i 7-morowe, cięcia z kireji („や", „けり", „かな"). Każda fraza opatrzona liczbą
   mor wyliczoną przez `mora.py`. NIE dodawać fraz polskich.
5. `generator.py` — Hitch Haiku: dobór fraz do wzorca 5/7/5 z ważeniem powiązań
   semantycznych (na start: współdzielone kategorie), randomizacja z seedem;
   output wierszem japońskim (plus opcjonalnie rōmaji w `--romaji`).
6. CLI: `python3 -m openhaiku` wypisuje haiku; opcje `--seed`, `--count`.
7. Jakość: kara za powtórzenia, wymuszenie kireji między linią 2 a 3, pory roku wg daty.
8. Test metryczny whole-pipeline: 100 wygenerowanych haiku, wszystkie 5-7-5 w morach.

## Zasady

- Nigdy nie psuj działającego kodu bez testu to potwierdzającego.
- Jedna iteracja = jeden sensowny krok naprzód + lina w README + push + powiadomienie.
- Jeśli push się nie uda (np. brak dostępu), nadal commituj lokalnie i napisz o tym
  w powiadomieniu zamiast milczeć.
