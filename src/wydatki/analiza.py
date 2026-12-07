from dataclasses import replace

import pandas as pd

from wydatki.bledy import BladDanych
from wydatki.kategoryzacja import Kategoryzator
from wydatki.modele import Transakcja


class Analizator:
    """Analizuje wydatki (transakcje z ujemną kwotą); kwoty w wynikach są dodatnie."""

    def __init__(self, transakcje: list[Transakcja], kategoryzator: Kategoryzator):
        # Kompozycja: Analizator zawiera Kategoryzator oraz listę transakcji.
        self.kategoryzator = kategoryzator
        # Transakcje są niezmienne, więc tworzymy kopie z przypisaną kategorią
        # (replace); lista przekazana z zewnątrz pozostaje nietknięta. ((frozen=True))
        self.transakcje = [
            replace(t, kategoria=kategoryzator.kategoryzuj(t.opis)) for t in transakcje
        ]

    def _wydatki(self) -> pd.DataFrame:
        wiersze = [
            {"data": t.data, "kategoria": t.kategoria, "kwota": -t.kwota}
            for t in self.transakcje
            if t.kwota < 0 # wpływy (np. pensja) pomijamy
        ]
        # columns=... gwarantuje poprawne kolumny także dla pustej listy
        ramka = pd.DataFrame(wiersze, columns=["data", "kategoria", "kwota"])
        ramka["data"] = pd.to_datetime(ramka["data"])
        ramka["miesiac"] = ramka["data"].dt.strftime("%Y-%m")
        ramka["rok"] = ramka["data"].dt.year
        return ramka

    def suma_miesieczna(self) -> pd.Series:
        return self._wydatki().groupby("miesiac")["kwota"].sum()

    def suma_roczna(self) -> pd.Series:
        return self._wydatki().groupby("rok")["kwota"].sum()

    def suma_wg_kategorii(self) -> pd.Series:
        wynik = self._wydatki().groupby("kategoria")["kwota"].sum()
        return wynik.sort_values(ascending=False)

    def porownaj_miesiace(self, miesiac_a: str, miesiac_b: str) -> pd.DataFrame:
        ramka = self._wydatki()
        dostepne = set(ramka["miesiac"])
        for miesiac in (miesiac_a, miesiac_b):
            if miesiac not in dostepne:
                raise BladDanych(f"Brak wydatków w miesiącu {miesiac}")
        wynik = pd.DataFrame({
            miesiac: ramka[ramka["miesiac"] == miesiac].groupby("kategoria")["kwota"].sum()
            for miesiac in (miesiac_a, miesiac_b)
        }).fillna(0.0)
        wynik["roznica"] = wynik[miesiac_b] - wynik[miesiac_a]
        return wynik

    def top_wydatki(self, n: int = 5) -> list[Transakcja]:
        wydatki = [t for t in self.transakcje if t.kwota < 0]
        return sorted(wydatki, key=lambda t: t.kwota)[:n]