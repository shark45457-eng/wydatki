from dataclasses import dataclass
from datetime import date
# frozen=True: obiekt jest niezmienny po utworzeniu, więc żaden fragment programu
# nie zmieni przypadkiem danych transakcji. Kopię z nową kategorią tworzy
# dataclasses.replace (patrz Analizator).

@dataclass(frozen=True)
class Transakcja:
    data: date
    opis: str
    kwota: float  # wydatki ujemne, wpływy dodatnie
    kategoria: str = "inne"  # domyślnie, dopóki Kategoryzator nie przypisze innej