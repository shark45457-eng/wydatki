import json

import pytest

from wydatki.bledy import BladKategoryzacji
from wydatki.kategoryzacja import Kategoryzator

REGULY = {"jedzenie": ["biedronka", "lidl"], "transport": ["uber", "orlen"]}


def test_dopasowanie_slowa():
    assert Kategoryzator(REGULY).kategoryzuj("Zakupy Lidl 05.10") == "jedzenie"


def test_wielkosc_liter_nie_ma_znaczenia():
    assert Kategoryzator(REGULY).kategoryzuj("UBER TRIP") == "transport"


def test_brak_dopasowania_daje_inne():
    assert Kategoryzator(REGULY).kategoryzuj("Kino") == "inne"


def test_bledne_reguly():
    with pytest.raises(BladKategoryzacji):
        Kategoryzator({"jedzenie": "lidl"})


def test_z_json(tmp_path):
    plik = tmp_path / "reguly.json"
    plik.write_text(json.dumps(REGULY), encoding="utf-8")
    assert Kategoryzator.z_json(plik).kategoryzuj("Orlen") == "transport"


def test_z_json_bledny_plik(tmp_path):
    plik = tmp_path / "reguly.json"
    plik.write_text("{to nie json", encoding="utf-8")
    with pytest.raises(BladKategoryzacji):
        Kategoryzator.z_json(plik)