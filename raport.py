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
    return


@app.cell
def _(analizator, wykresy):
    porownanie = analizator.porownaj_miesiace("2026-09", "2026-10")
    wykresy.wykres_porownania(porownanie)
    return


@app.cell
def _(analizator, miesieczne, mo):
    mo.hstack([
        miesieczne.to_frame("zł"),
        analizator.suma_roczna().to_frame("zł"),
    ])
    return


if __name__ == "__main__":
    app.run()
