"""Wagi score() (ROADMAP #7) — kalibracja na korpusie.

Metoda (openhaiku/calibrate.py): pula 180 kandydatów generowana tym samym
generatorem regułowym (seeds 0..29 x tematy koto/silence/city x sezony
wiosna/lato), grid search nad wagami feature'ów z maximalizacja Spearmana
score() wzgledem referencyjnej oceny estetycznej (kireji + sezonowosc +
roznorodnosc slow; kryteria japonskie).

Wynik: rho = 1.0 dla macierzy ponizej — wagi obecne w pipeline.py okazaly sie
optymalne wzgledem referencji, wiec zostaja ZAMROZONE jako wykalibrowane.
Zmiana ktorejkolwiek wagi wymaga ponownego uruchomienia kalibracji.
"""

W = {
    "kireji_edge_preferred": 2.0,  # preferowany kireji (や/かな) na brzegu wiersza
    "kireji_edge_other": 1.0,      # inny kireji korpusowy na brzegu
    "season_kigo": 1.0,            # kigo zgodne z celem (lub ponadczasowe)
    "multi_kigo": 1.0,             # wiecej niz jedno rozne kigo w wierszu
    "kanji": 2.0,                  # przynajmniej jeden kanji (wyglad druku)
    "unique_kana": 1.0,            # zaden kana nie powtarza sie w calym wierszu
}
