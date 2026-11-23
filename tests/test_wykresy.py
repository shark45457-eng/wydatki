import pandas as pd
import pytest
from matplotlib.figure import Figure

from wydatki.bledy import BladDanych
from wydatki.wykresy import wykres_porownania, wykres_struktury, wykres_trendu


def test_wykres_struktury():
    dane = pd.Series({"jedzenie": 70.0, "transport": 30.0})
    assert isinstance(wykres_struktury(dane), Figure)


def test_wykres_trendu():
    dane = pd.Series({"2026-10": 80.0, "2026-11": 20.0})
    assert isinstance(wykres_trendu(dane), Figure)


def test_wykres_porownania():
    dane = pd.DataFrame(
        {"2026-10": [50.0, 30.0], "2026-11": [20.0, 0.0], "roznica": [-30.0, -30.0]},
        index=["jedzenie", "transport"],
    )
    assert isinstance(wykres_porownania(dane), Figure)


def test_pusty_wykres_zglasza_wyjatek():
    with pytest.raises(BladDanych):
        wykres_struktury(pd.Series(dtype=float))