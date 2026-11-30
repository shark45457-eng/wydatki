import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    from pathlib import Path

    from wydatki import wykresy
    from wydatki.analiza import Analizator
    from wydatki.kategoryzacja import Kategoryzator
    from wydatki.wczytywanie import wybierz_importer

    return Analizator, Kategoryzator, Path, mo, wybierz_importer, wykresy


@app.cell
def _(Analizator, Kategoryzator, Path, mo, wybierz_importer):
    sciezka = Path("data/przyklad.csv")
    transakcje = wybierz_importer(sciezka).wczytaj(sciezka)
    analizator = Analizator(transakcje, Kategoryzator.z_json("data/reguly.json"))
    mo.md(f"Wczytano **{len(transakcje)}** transakcji z pliku `{sciezka}`.")
    return (analizator,)


@app.cell
def _(analizator, wykresy):
    miesieczne = analizator.suma_miesieczna()
    wykresy.wykres_trendu(miesieczne)
    return (miesieczne,)


@app.cell
def _(analizator, wykresy):
    kategorie = analizator.suma_wg_kategorii()
    wykresy.wykres_struktury(kategorie)
    return (kategorie,)


@app.cell
def _(analizator, wykresy):
    porownanie = analizator.porownaj_miesiace("2026-09", "2026-10")
    wykresy.wykres_porownania(porownanie)
    return (porownanie,)


@app.cell
def _(analizator, miesieczne, mo):
    mo.hstack([
        miesieczne.to_frame("zł"),
        analizator.suma_roczna().to_frame("zł"),
    ])
    return


@app.cell
def _(kategorie, miesieczne, mo, porownanie):
    udzial = kategorie.iloc[0] / kategorie.sum() * 100
    bez_czynszu = kategorie.drop("mieszkanie").sum()
    mo.md(f"""
    ## Wnioski

    - Największy wydatek to kategoria **{kategorie.index[0]}**: {kategorie.iloc[0]:.0f} zł, czyli {udzial:.0f}% wszystkich wydatków. To stały czynsz, więc nie da się go łatwo zmniejszyć.
    - Bez czynszu na pozostałe kategorie poszło {bez_czynszu:.0f} zł, najwięcej na jedzenie ({kategorie["jedzenie"]:.0f} zł).
    - Wydatki miesięczne są dość stabilne: od {miesieczne.min():.0f} zł do {miesieczne.max():.0f} zł. Najwięcej wydano w miesiącu {miesieczne.idxmax()}.
    - Między wrześniem a październikiem najbardziej wzrosły wydatki na **{porownanie["roznica"].idxmax()}** (+{porownanie["roznica"].max():.0f} zł), bo w październiku doszły zakupy paliwa.
    - Dane za listopad są niepełne (kończą się 15 listopada), więc nie można ich uczciwie porównywać z poprzednimi miesiącами.
    - Gdyby trzeba było oszczędzać, najłatwiej ograniczyć transport i rozrywkę, bo to wydatki zmienne.
    """)
    return


if __name__ == "__main__":
    app.run()
