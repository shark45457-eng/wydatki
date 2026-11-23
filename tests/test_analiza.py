from datetime import date

import pytest

from wydatki.analiza import Analizator
from wydatki.bledy import BladDanych
from wydatki.kategoryzacja import Kategoryzator
from wydatki.modele import Transakcja

DANE = [
    Transakcja(date(2026, 10, 1), "Lidl", -50.0),
    Transakcja(date(2026, 10, 15), "Uber", -30.0),
    Transakcja(date(2026, 11, 2), "Lidl", -20.0),
    Transakcja(date(2026, 11, 5), "Pensja", 4500.0),
]
REGULY = {"jedzenie": ["lidl"], "transport": ["uber"]}


def stworz(dane=DANE):
    return Analizator(dane, Kategoryzator(REGULY))


def test_suma_miesieczna_pomija_wplywy():
    wynik = stworz().suma_miesieczna()
    assert wynik["2026-10"] == pytest.approx(80.0)
    assert wynik["2026-11"] == pytest.approx(20.0)


def test_suma_roczna():
    assert stworz().suma_roczna()[2026] == pytest.approx(100.0)


def test_suma_wg_kategorii_posortowana_malejaco():
    wynik = stworz().suma_wg_kategorii()
    assert wynik.index[0] == "jedzenie"
    assert wynik["jedzenie"] == pytest.approx(70.0)
    assert wynik["transport"] == pytest.approx(30.0)


def test_porownaj_miesiace():
    wynik = stworz().porownaj_miesiace("2026-10", "2026-11")
    assert wynik.loc["jedzenie", "roznica"] == pytest.approx(-30.0)
    assert wynik.loc["transport", "2026-11"] == 0


def test_porownaj_miesiace_brak_miesiaca():
    with pytest.raises(BladDanych):
        stworz().porownaj_miesiace("2026-10", "2030-01")


def test_top_wydatki():
    wynik = stworz().top_wydatki(1)
    assert len(wynik) == 1
    assert wynik[0].opis == "Lidl"
    assert wynik[0].kwota == pytest.approx(-50.0)


def test_pusta_lista_transakcji():
    assert stworz([]).suma_miesieczna().empty