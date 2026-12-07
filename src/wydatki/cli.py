import argparse

from wydatki.analiza import Analizator
from wydatki.baza import Repozytorium
from wydatki.bledy import BladAnalizatora
from wydatki.kategoryzacja import Kategoryzator
from wydatki.wczytywanie import wybierz_importer


def main() -> None:
    # Definicja argumentów wiersza poleceń.
    parser = argparse.ArgumentParser(description="Analizator wydatków osobistych")
    parser.add_argument("plik", help="plik CSV lub XLSX z transakcjami")
    parser.add_argument("--reguly", default="data/reguly.json", help="plik JSON z regułami")
    parser.add_argument("--baza", help="plik SQLite, do którego zapisać historię (np. wydatki.db)")
    args = parser.parse_args()
    try:
        # Wczytanie pliku -> przypisanie kategorii i analiza -> (opcjonalnie) zapis do bazy.
        transakcje = wybierz_importer(args.plik).wczytaj(args.plik)
        analizator = Analizator(transakcje, Kategoryzator.z_json(args.reguly))
        if args.baza:
            Repozytorium(f"sqlite:///{args.baza}").zapisz(analizator.transakcje)
            print(f"Zapisano {len(analizator.transakcje)} transakcji do {args.baza}\n")
    except BladAnalizatora as e:
        # Każdy własny wyjątek kończy program krótkim komunikatem zamiast długiego błędu Pythona.
        raise SystemExit(f"Błąd: {e}")
    print("Wydatki miesięczne (zł):")
    print(analizator.suma_miesieczna().round(2).to_string())
    print("\nWydatki wg kategorii (zł):")
    print(analizator.suma_wg_kategorii().round(2).to_string())


if __name__ == "__main__":
    main()