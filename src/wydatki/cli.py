import argparse

from wydatki.analiza import Analizator
from wydatki.bledy import BladAnalizatora
from wydatki.kategoryzacja import Kategoryzator
from wydatki.wczytywanie import wybierz_importer


def main() -> None:
    parser = argparse.ArgumentParser(description="Analizator wydatków osobistych")
    parser.add_argument("plik", help="plik CSV lub XLSX z transakcjami")
    parser.add_argument("--reguly", default="data/reguly.json", help="plik JSON z regułami")
    args = parser.parse_args()
    try:
        transakcje = wybierz_importer(args.plik).wczytaj(args.plik)
        analizator = Analizator(transakcje, Kategoryzator.z_json(args.reguly))
    except BladAnalizatora as e:
        raise SystemExit(f"Błąd: {e}")
    print("Wydatki miesięczne (zł):")
    print(analizator.suma_miesieczna().round(2).to_string())
    print("\nWydatki wg kategorii (zł):")
    print(analizator.suma_wg_kategorii().round(2).to_string())


if __name__ == "__main__":
    main()