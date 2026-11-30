\# Analizator wydatków osobistych



Projekt zaliczeniowy z Pythona, temat 4.5, poziom 4.

Autor: Vladyslav Kyselov



\## Opis



Program wczytuje transakcje z pliku CSV lub Excel, przypisuje im kategorie

na podstawie słów kluczowych, liczy sumy wydatków (miesięczne, roczne, według kategorii)

i rysuje wykresy. Wyniki są w raporcie marimo.



\## Uruchomienie



Potrzebny jest uv.



&#x20;   uv sync

&#x20;   uv run pytest -v

&#x20;   uv run marimo edit raport.py



\## Dane



Plik musi mieć kolumny data, opis, kwota (data w formacie RRRR-MM-DD).

Wydatki mają kwotę ujemną. Przykład jest w folderze data.

Reguły kategorii są w pliku data/reguly.json.



\## Klasy



\- Transakcja - jedna transakcja z pliku

\- Importer - klasa abstrakcyjna, jej podklasy to CsvImporter i ExcelImporter

\- Kategoryzator - przypisuje kategorię na podstawie opisu

\- Analizator - liczy sumy i porównania, zawiera listę transakcji i Kategoryzator

\- BladAnalizatora - wyjątek bazowy, a jego podklasy to BladFormatu, BladDanych i BladKategoryzacji



Dziedziczenie i polimorfizm: CsvImporter i ExcelImporter dziedziczą po Importer.

Kompozycja: Analizator zawiera Kategoryzator.



\## Rozszerzenie



Obsługa wielu formatów wejściowych. Funkcja wybierz\_importer wybiera

CsvImporter albo ExcelImporter na podstawie rozszerzenia pliku.

Nowy format to nowa podklasa Importer, bez zmian w reszcie kodu.



\## Testy



Uruchomienie: uv run pytest -v

