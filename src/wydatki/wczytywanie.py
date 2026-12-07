import csv
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path

import pandas as pd

from wydatki.bledy import BladDanych, BladFormatu
from wydatki.modele import Transakcja

# Wczytywanie transakcji z plików.
# Importer to wspólny szablon (dziedziczenie i polimorfizm): CsvImporter
# i ExcelImporter różnią się tylko sposobem odczytu surowych wierszy.

class Importer(ABC):
    """Wspólny przepis: odczyt surowych wierszy (zależy od formatu) + walidacja."""

    WYMAGANE = ("data", "opis", "kwota")  # Kolumny, które musi mieć każdy plik wejściowy. (jako const)

    @abstractmethod
    def _czytaj(self, sciezka: Path) -> tuple[list[str], list[dict]]:
        """Zwraca (nazwy kolumn, wiersze jako słowniki tekstów)."""

    def wczytaj(self, sciezka) -> list[Transakcja]:
        sciezka = Path(sciezka) # przyjmuje tekst zarówno
        if not sciezka.is_file():
            raise BladFormatu(f"Nie znaleziono pliku: {sciezka}")
        # Polimorfizm: wykona się wersja _czytaj z CsvImporter albo ExcelImporter.
        kolumny, wiersze = self._czytaj(sciezka)
        # Plik musi zawierać wszystkie wymagane kolumny.
        brakujace = [k for k in self.WYMAGANE if k not in kolumny]
        if brakujace:
            raise BladFormatu(f"Brak wymaganych kolumn: {', '.join(brakujace)}")
        return [
            self._wiersz_na_transakcje(nr, wiersz)
            for nr, wiersz in enumerate(wiersze, start=2)  # wiersz 1 = nagłówek
        ]

    @staticmethod
    def _wiersz_na_transakcje(nr: int, wiersz: dict) -> Transakcja:
        try:
            return Transakcja(
                data=datetime.fromisoformat(wiersz["data"].strip()).date(),
                opis=wiersz["opis"].strip(),
                kwota=float(wiersz["kwota"].replace(",", ".")),
            )
        except (ValueError, AttributeError) as e:
            # ValueError: zła data lub liczba; AttributeError: pusta komórka (None).
            # "from e" zachowuje oryginalną przyczynę błędu.
            raise BladDanych(f"Wiersz {nr}: {e}") from e


class CsvImporter(Importer):
    def _czytaj(self, sciezka: Path):
        try:
            with sciezka.open(newline="", encoding="utf-8-sig") as plik:
                czytnik = csv.DictReader(plik)  # każdy wiersz jako słownik kolumna -> wartość
                kolumny = list(czytnik.fieldnames or [])
                wiersze = list(czytnik) # czytamy wszystko, póki plik jest otwarty
        except (UnicodeDecodeError, csv.Error) as e:
            raise BladFormatu(f"Nie można odczytać pliku CSV: {e}") from e
        return kolumny, wiersze


class ExcelImporter(Importer):
    def _czytaj(self, sciezka: Path):
        try:
            # dtype=str: wszystko jako tekst, więc wspólny kod parsowania działa tak samo
            # jak dla CSV; keep_default_na=False: puste komórki to "", a nie NaN
            ramka = pd.read_excel(sciezka, dtype=str, keep_default_na=False)
        except Exception as e:
            raise BladFormatu(f"Nie można odczytać pliku Excel: {e}") from e
        return list(ramka.columns), ramka.to_dict("records")


IMPORTERY = {".csv": CsvImporter, ".xlsx": ExcelImporter}


def wybierz_importer(sciezka) -> Importer:
    rozszerzenie = Path(sciezka).suffix.lower()
    try:
        return IMPORTERY[rozszerzenie]()
    except KeyError:
        raise BladFormatu(f"Nieobsługiwany format pliku: '{rozszerzenie}'") from None