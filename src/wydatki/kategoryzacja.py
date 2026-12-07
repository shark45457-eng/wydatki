import json
from pathlib import Path

from wydatki.bledy import BladKategoryzacji


class Kategoryzator:
    """Przypisuje kategorię transakcji na podstawie słów kluczowych w opisie."""
    def __init__(self, reguly: dict[str, list[str]]):
        # Reguły muszą mieć postać {kategoria: [słowa kluczowe]}, inaczej zgłaszamy błąd.

        if not isinstance(reguly, dict) or not all(
            isinstance(slowa, list) and all(isinstance(s, str) for s in slowa)
            for slowa in reguly.values()
        ):
            raise BladKategoryzacji("Reguły muszą mieć postać {kategoria: [słowa kluczowe]}")
        # Słowa zapisujemy małymi literami, żeby wielkość liter nie miała znaczenia.
        self.reguly = {k: [s.lower() for s in v] for k, v in reguly.items()}

    @classmethod
    def z_json(cls, sciezka) -> "Kategoryzator":
        """Alternatywny konstruktor: wczytuje reguły z pliku JSON."""
        try:
            with Path(sciezka).open(encoding="utf-8") as plik:
                return cls(json.load(plik))
        except (OSError, json.JSONDecodeError) as e:
            raise BladKategoryzacji(f"Nie można wczytać reguł: {e}") from e

    def kategoryzuj(self, opis: str) -> str:
        """Zwraca pierwszą pasującą kategorię albo "inne"."""
        opis = opis.lower()
        for kategoria, slowa in self.reguly.items():
            if any(slowo in opis for slowo in slowa):   # any(...) - prawda jeżeli wystepuję choć jeden klucz
                return kategoria
        return "inne"