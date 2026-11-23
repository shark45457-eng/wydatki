from datetime import date

from wydatki.modele import Transakcja


def test_domyslna_kategoria():
    t = Transakcja(date(2026, 10, 1), "Lidl", -10.0)
    assert t.kategoria == "inne"