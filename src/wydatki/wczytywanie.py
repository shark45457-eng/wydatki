import csv
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path

import pandas as pd

from wydatki.bledy import BladDanych, BladFormatu
from wydatki.modele import Transakcja


class Importer(ABC):
    """Wspólny przepis: odczyt surowych wierszy (zależy od formatu) + walidacja."""

    WYMAGANE = ("data", "opis", "kwota")

    @abstractmethod
    def _czytaj(self, sciezka: Path) -> tuple[list[str], list[dict]]:
        """Zwraca (nazwy kolumn, wiersze jako słowniki tekstów)."""

    def wczytaj(self, sciezka) -> list[Transakcja]:
        sciezka = Path(sciezka)
        if not sciezka.is_file():
            raise BladFormatu(f"Nie znaleziono pliku: {sciezka}")
        kolumny, wiersze = self._czytaj(sciezka)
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
            raise BladDanych(f"Wiersz {nr}: {e}") from e


class CsvImporter(Importer):
    def _czytaj(self, sciezka: Path):
        try:
            with sciezka.open(newline="", encoding="utf-8-sig") as plik:
                czytnik = csv.DictReader(plik)
                kolumny = list(czytnik.fieldnames or [])
                wiersze = list(czytnik)
        except (UnicodeDecodeError, csv.Error) as e:
            raise BladFormatu(f"Nie można odczytać pliku CSV: {e}") from e
        return kolumny, wiersze


class ExcelImporter(Importer):
    def _czytaj(self, sciezka: Path):
        try:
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