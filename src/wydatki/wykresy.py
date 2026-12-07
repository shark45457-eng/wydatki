import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure

from wydatki.bledy import BladDanych

# Funkcje rysujące wykresy. Każda zwraca obiekt Figure, dzięki czemu wykres można
# pokazać w raporcie marimo i przetestować bez otwierania okna.
def _sprawdz(dane) -> None:
    if dane.empty:
        raise BladDanych("Brak danych do narysowania wykresu")


def wykres_struktury(suma_wg_kategorii: pd.Series) -> Figure:
    _sprawdz(suma_wg_kategorii)
    fig, ax = plt.subplots()
    suma_wg_kategorii.sort_values().plot.barh(ax=ax)
    ax.set_title("Struktura wydatków wg kategorii")
    ax.set_xlabel("Suma wydatków (zł)")
    plt.close(fig) # nie zostawiamy otwartego okna ani figury w pamięci pyplot
    return fig


def wykres_trendu(suma_miesieczna: pd.Series) -> Figure:
    _sprawdz(suma_miesieczna)
    fig, ax = plt.subplots()
    suma_miesieczna.plot(ax=ax, marker="o")
    ax.set_title("Wydatki miesięczne")
    ax.set_ylabel("zł")
    plt.close(fig)
    return fig


def wykres_porownania(porownanie: pd.DataFrame) -> Figure:
    _sprawdz(porownanie)
    fig, ax = plt.subplots()
    # kolumna "roznica" jest pomocnicza, na wykresie pokazujemy tylko same miesiące
    porownanie.drop(columns="roznica").plot.bar(ax=ax)
    ax.set_title("Porównanie miesięcy wg kategorii")
    ax.set_ylabel("zł")
    plt.close(fig)
    return fig