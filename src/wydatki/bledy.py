class BladAnalizatora(Exception):
    """Bazowy wyjątek aplikacji."""


class BladFormatu(BladAnalizatora):
    """Brak pliku, brak wymaganych kolumn lub uszkodzony plik."""


class BladDanych(BladAnalizatora):
    """Niepoprawna wartość (data, kwota) w wierszu pliku."""


class BladKategoryzacji(BladAnalizatora):
    """Niepoprawne reguły kategoryzacji."""


class BladDuplikatu(BladAnalizatora):
    """Taka transakcja już istnieje w bazie."""