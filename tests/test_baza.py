from datetime import date

import pytest

from wydatki.baza import Repozytorium
from wydatki.bledy import BladDanych, BladDuplikatu
from wydatki.modele import Transakcja


def test_zapis_i_odczyt():
    repo = Repozytorium()
    repo.zapisz([
        Transakcja(date(2026, 10, 1), "Lidl", -50.0, "jedzenie"),
        Transakcja(date(2026, 10, 2), "Uber", -30.0, "transport"),
    ])
    wynik = repo.wczytaj()
    assert len(wynik) == 2
    assert wynik[0].kategoria == "jedzenie"


def test_duplikat_zglasza_blad_duplikatu():
    repo = Repozytorium()
    t = Transakcja(date(2026, 10, 1), "Lidl", -50.0, "jedzenie")
    repo.zapisz([t])
    with pytest.raises(BladDuplikatu):
        repo.zapisz([t])


def test_kwota_zero_zglasza_blad_danych():
    repo = Repozytorium()
    with pytest.raises(BladDanych):
        repo.zapisz([Transakcja(date(2026, 10, 1), "Test", 0.0, "inne")])