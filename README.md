# Analizator wydatkГіw osobistych

Projekt zaliczeniowy z Pythona, temat 4.5, poziom 4.

Autor: Vladyslav Kyselov

## Opis

Program wczytuje transakcje z pliku CSV lub Excel, przypisuje im kategorie

na podstawie sЕ‚Гіw kluczowych, liczy sumy wydatkГіw (miesiД™czne, roczne, wedЕ‚ug kategorii)

i rysuje wykresy. Wyniki sД… w raporcie marimo.

## Uruchomienie

Potrzebny jest uv.

```

uv sync

uv run pytest -v

uv run marimo edit raport.py

```

## Dane

Plik musi mieД‡ kolumny data, opis, kwota (data w formacie RRRR-MM-DD).

Wydatki majД… kwotД™ ujemnД…. PrzykЕ‚ad jest w folderze data.

ReguЕ‚y kategorii sД… w pliku data/reguly.json.

## Klasy

- Transakcja - jedna transakcja z pliku

- Importer - klasa abstrakcyjna, jej podklasy to CsvImporter i ExcelImporter

- Kategoryzator - przypisuje kategoriД™ na podstawie opisu

- Analizator - liczy sumy i porГіwnania, zawiera listД™ transakcji i Kategoryzator

- BladAnalizatora - wyjД…tek bazowy, a jego podklasy to BladFormatu, BladDanych i BladKategoryzacji

Dziedziczenie i polimorfizm: CsvImporter i ExcelImporter dziedziczД… po Importer.

Kompozycja: Analizator zawiera Kategoryzator.

## Rozszerzenie

ObsЕ‚uga wielu formatГіw wejЕ›ciowych. Funkcja wybierz_importer wybiera

CsvImporter albo ExcelImporter na podstawie rozszerzenia pliku.

Nowy format to nowa podklasa Importer, bez zmian w reszcie kodu.

## Testy

Uruchomienie: uv run pytest -v


