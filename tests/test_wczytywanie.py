from datetime import date

import pandas as pd
import pytest

from wydatki.bledy import BladDanych, BladFormatu
from wydatki.wczytywanie import CsvImporter, ExcelImporter, wybierz_importer


def zapisz_csv(tmp_path, tresc):
    plik = tmp_path / "dane.csv"
    plik.write_text(tresc, encoding="utf-8")
    return plik


def test_csv_poprawny(tmp_path):
    plik = zapisz_csv(tmp_path, "data,opis,kwota\n2026-10-01,Biedronka,-85.40\n")
    wynik = CsvImporter().wczytaj(plik)
    assert len(wynik) == 1
    assert wynik[0].data == date(2026, 10, 1)
    assert wynik[0].kwota == pytest.approx(-85.40)


def test_csv_brak_kolumny(tmp_path):
    plik = zapisz_csv(tmp_path, "data,opis\n2026-10-01,Biedronka\n")
    with pytest.raises(BladFormatu, match="kwota"):
        CsvImporter().wczytaj(plik)


def test_csv_zla_kwota_podaje_numer_wiersza(tmp_path):
    plik = zapisz_csv(tmp_path, "data,opis,kwota\n2026-10-01,Biedronka,abc\n")
    with pytest.raises(BladDanych, match="Wiersz 2"):
        CsvImporter().wczytaj(plik)


def test_csv_zla_data_w_drugim_wierszu(tmp_path):
    plik = zapisz_csv(
        tmp_path, "data,opis,kwota\n2026-10-01,Lidl,-10\nwczoraj,Uber,-20\n"
    )
    with pytest.raises(BladDanych, match="Wiersz 3"):
        CsvImporter().wczytaj(plik)


def test_csv_pusty_plik(tmp_path):
    plik = zapisz_csv(tmp_path, "")
    with pytest.raises(BladFormatu):
        CsvImporter().wczytaj(plik)


def test_brak_pliku(tmp_path):
    with pytest.raises(BladFormatu):
        CsvImporter().wczytaj(tmp_path / "nie_ma.csv")


def test_excel_poprawny(tmp_path):
    plik = tmp_path / "dane.xlsx"
    pd.DataFrame(
        {"data": [date(2026, 10, 1)], "opis": ["Lidl"], "kwota": [-62.1]}
    ).to_excel(plik, index=False)
    wynik = ExcelImporter().wczytaj(plik)
    assert wynik[0].opis == "Lidl"
    assert wynik[0].data == date(2026, 10, 1)
    assert wynik[0].kwota == pytest.approx(-62.1)


def test_excel_uszkodzony_plik(tmp_path):
    plik = tmp_path / "zly.xlsx"
    plik.write_bytes(b"to nie jest excel")
    with pytest.raises(BladFormatu):
        ExcelImporter().wczytaj(plik)


def test_wybierz_importer_wg_rozszerzenia():
    assert isinstance(wybierz_importer("a.csv"), CsvImporter)
    assert isinstance(wybierz_importer("A.XLSX"), ExcelImporter)


def test_wybierz_importer_nieznany_format():
    with pytest.raises(BladFormatu):
        wybierz_importer("a.txt")