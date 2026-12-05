# Analizator wydatków osobistych

Projekt zaliczeniowy z Pythona, temat 4.5, poziom 4.
Autor: Vladyslav Kyselov

## Opis

Program wczytuje transakcje z pliku CSV lub Excel, przypisuje im kategorie
na podstawie słów kluczowych, liczy sumy wydatków (miesięczne, roczne, według kategorii)
i rysuje wykresy. Wyniki są w raporcie marimo. Historię transakcji można zapisać w SQLite.

## Uruchomienie

Potrzebny jest uv.

```
uv sync
uv run pytest
uv run wydatki data/przyklad.csv
uv run wydatki data/przyklad.csv --baza wydatki.db
uv run marimo edit raport.py
```

Opcja --baza zapisuje transakcje do pliku SQLite. Ponowne zapisanie tych samych
danych zgłasza błąd (duplikat), dlatego przed powtórzeniem trzeba usunąć plik wydatki.db.

## Testy

Testy pytest są w katalogu tests/. Uruchomienie: uv run pytest -v
Testy sprawdzają wczytywanie plików (w tym błędne dane i własne wyjątki
przez pytest.raises), kategoryzację, analizę, wykresy oraz zapis do bazy w pamięci.

## Dane

Plik musi mieć kolumny data, opis, kwota (data w formacie RRRR-MM-DD).
Wydatki mają kwotę ujemną. Przykład jest w folderze data.
Reguły kategorii są w pliku data/reguly.json.

## Klasy

- Transakcja - jedna transakcja z pliku
- Importer - klasa abstrakcyjna, jej podklasy to CsvImporter i ExcelImporter
- Kategoryzator - przypisuje kategorię na podstawie opisu
- Analizator - liczy sumy i porównania, zawiera listę transakcji i Kategoryzator
- Repozytorium - zapisuje i odczytuje transakcje z SQLite (modele KategoriaDB i TransakcjaDB)
- BladAnalizatora - wyjątek bazowy, jego podklasy to BladFormatu, BladDanych,
  BladKategoryzacji i BladDuplikatu

Dziedziczenie i polimorfizm: CsvImporter i ExcelImporter dziedziczą po Importer.
Kompozycja: Analizator zawiera Kategoryzator.

## Rozszerzenia

1. Obsługa wielu formatów wejściowych. Funkcja wybierz_importer wybiera
   CsvImporter albo ExcelImporter na podstawie rozszerzenia pliku.
   Nowy format to nowa podklasa Importer, bez zmian w reszcie kodu.
2. Zapis historii w SQLite (SQLAlchemy, moduł baza.py). Dzięki temu dane
   można przechowywać między uruchomieniami. Uruchomienie: opcja --baza.
   Testy na bazie w pamięci sprawdzają zapis, odczyt i zgłaszanie wyjątków.

## Baza danych

```mermaid
erDiagram
    KATEGORIE ||--o{ TRANSAKCJE : "ma"
    KATEGORIE {
        int id PK
        string nazwa UK
    }
    TRANSAKCJE {
        int id PK
        date data
        string opis
        float kwota
        int kategoria_id FK
    }
```

Relacja 1-N: jedna kategoria ma wiele transakcji.
Ograniczenia: nazwa kategorii jest unikalna, unikalna jest też kombinacja
(data, opis, kwota), a kwota nie może być równa 0 (CHECK).
Duplikat zgłasza wyjątek BladDuplikatu, a kwota równa 0 wyjątek BladDanych.