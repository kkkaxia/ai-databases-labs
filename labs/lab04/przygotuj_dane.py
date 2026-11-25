"""Przygotowanie pliku penguins_mongo.json (JSON Lines) zgodnego z Tabelą 1 instrukcji.

Źródło: oficjalny zbiór palmerpenguins (Horst, Hill, Gorman), licencja CC0,
plik inst/extdata/penguins.csv z repozytorium github.com/allisonhorst/palmerpenguins.

Każdy wiersz CSV staje się jednym dokumentem JSON w osobnej linii.
Wartości "NA" zapisywane są jako null (braki danych zostają w zbiorze celowo).
Typy pól jak w Tabeli 1: bill_* - liczba (double), flipper/body_mass/year - liczba całkowita.

Użycie:
    python3 skrypty/przygotuj_dane.py materialy/palmerpenguins/penguins.csv lab04/data/penguins_mongo.json
"""

import csv
import json
import sys
from collections import Counter

POLA = [
    ("species", str),
    ("island", str),
    ("bill_length_mm", float),
    ("bill_depth_mm", float),
    ("flipper_length_mm", int),
    ("body_mass_g", int),
    ("sex", str),
    ("year", int),
]


def konwertuj(wartosc, typ):
    if wartosc is None or wartosc.strip() in ("", "NA"):
        return None
    if typ is str:
        return wartosc.strip()
    return typ(wartosc)


def main(wejscie, wyjscie):
    dokumenty = []
    with open(wejscie, newline="", encoding="utf-8") as f:
        czytnik = csv.DictReader(f)
        naglowek = czytnik.fieldnames
        oczekiwany = [nazwa for nazwa, _ in POLA]
        if naglowek != oczekiwany:
            sys.exit(f"Nieoczekiwany nagłówek CSV: {naglowek}")
        for wiersz in czytnik:
            dokumenty.append({nazwa: konwertuj(wiersz[nazwa], typ) for nazwa, typ in POLA})

    with open(wyjscie, "w", encoding="utf-8", newline="\n") as f:
        for dok in dokumenty:
            f.write(json.dumps(dok, ensure_ascii=False) + "\n")

    # krótka kontrola - te liczby podaje instrukcja
    bez_pomiarow = sum(1 for d in dokumenty if d["body_mass_g"] is None)
    bez_plci = sum(1 for d in dokumenty if d["sex"] is None)
    print(f"dokumentów: {len(dokumenty)} (oczekiwane 344)")
    print(f"bez pomiarów: {bez_pomiarow} (oczekiwane 2), bez płci: {bez_plci} (oczekiwane 11)")
    print("gatunki:", dict(Counter(d["species"] for d in dokumenty)))
    print("lata:", dict(sorted(Counter(d["year"] for d in dokumenty).items())))
    ok = len(dokumenty) == 344 and bez_pomiarow == 2 and bez_plci == 11
    print("KONTROLA:", "OK" if ok else "BŁĄD")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Użycie: python3 przygotuj_dane.py <penguins.csv> <penguins_mongo.json>")
    sys.exit(main(sys.argv[1], sys.argv[2]))
