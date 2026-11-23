from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Transakcja:
    data: date
    opis: str
    kwota: float  # wydatki ujemne, wpływy dodatnie
    kategoria: str = "inne"