def to_kanji_mix(line):
    """Zamien znane slowa kana na kanji; gramatyka zostaje w kanie.

    Tokenizacja lewo-prawo, najdluzszy pasujacy klucz KANJI_MAP wygrywa (np.
    'みず' przed 'み'). Partikuly, czasowniki i kireji nie sa w slowniku, wiec
    zostaja w kanie. Znaki poza kana (kanji z wcześniejszej konwersji, interpunkcja)
    przepuszczane sa bez zmian.
    """
    out = []
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        matched = None
        if "\u3041" <= ch <= "\u3096":     # pelna hiraigana startuje slowo
            for k in _KEYS:                # _KEYS posortowane malejaco po dlugosci
                if line.startswith(k, i):
                    matched = k
                    break
        if matched:
            out.append(KANJI_MAP[matched])
            i += len(matched)
        else:
            out.append(ch)
            i += 1
    return "".join(out)
