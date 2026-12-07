from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

from wydatki.bledy import BladDanych, BladDuplikatu
from wydatki.modele import Transakcja

# Opcjonalny zapis historii transakcji w SQLite (SQLAlchemy)
# Klasy KategoriaDB i TransakcjaDB opisują tabele; Repozytorium zapisuje i odczytuje dane
class Baza(DeclarativeBase): # Wspólna baza dla wszystkich modeli tabeli
    pass


class KategoriaDB(Baza): #Tabela kategorie: jedna kategoria ma wiele transakcj
    __tablename__ = "kategorie"

    id: Mapped[int] = mapped_column(primary_key=True) #klucz
    nazwa: Mapped[str] = mapped_column(unique=True) # nazwa = unikalna
    transakcje: Mapped[list["TransakcjaDB"]] = relationship(back_populates="kategoria")


class TransakcjaDB(Baza):
    __tablename__ = "transakcje"
    __table_args__ = (
        #blokuje duplikaty
        UniqueConstraint("data", "opis", "kwota", name="uq_transakcja"),
        CheckConstraint("kwota <> 0", name="ck_kwota_niezerowa"), # kwota równa 0 nie ma sensu
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[date]
    opis: Mapped[str]
    kwota: Mapped[float]
    kategoria_id: Mapped[int] = mapped_column(ForeignKey("kategorie.id")) #obcy klucz
    kategoria: Mapped[KategoriaDB] = relationship(back_populates="transakcje")


class Repozytorium:
    """Zapisuje i odczytuje transakcje z bazy SQLite."""

    def __init__(self, url: str = "sqlite://"):
        # "sqlite://" to baza w pamięci (używana w testach),
        # "sqlite:///plik.db" zapisuje dane do pliku.
        self.engine = create_engine(url)
        Baza.metadata.create_all(self.engine)  # tworzy tabele, jeśli ich jeszcze nie ma

    def zapisz(self, transakcje: list[Transakcja]) -> None:
        #Zapisuje transakcje; przy naruszeniu ograniczeń zgłasza własny wyjątek
        with Session(self.engine) as sesja:
            try:
                for t in transakcje:
                    # szukamy kategorii w bazie, a jeśli jej nie ma, tworzymy nową
                    kategoria = sesja.scalar(
                        select(KategoriaDB).where(KategoriaDB.nazwa == t.kategoria)
                    )
                    if kategoria is None:
                        kategoria = KategoriaDB(nazwa=t.kategoria)
                        sesja.add(kategoria)
                    sesja.add(
                        TransakcjaDB(
                            data=t.data, opis=t.opis, kwota=t.kwota, kategoria=kategoria
                        )
                    )
                sesja.commit() # dopiero tutaj wszystko zapisuje się w bazie
            except IntegrityError as e:
                sesja.rollback() # cofamy zmiany, żeby nie zostały zapisane częściowo
                if "UNIQUE" in str(e.orig).upper():
                    raise BladDuplikatu("Taka transakcja już istnieje w bazie") from e
                raise BladDanych(f"Niepoprawne dane: {e.orig}") from e
            # błąd SQLAlchemy zamieniamy na własny wyjątek aplikacji

    def wczytaj(self) -> list[Transakcja]:
        with Session(self.engine) as sesja:
            wiersze = sesja.scalars(select(TransakcjaDB).order_by(TransakcjaDB.data)).all()
            return [
                Transakcja(w.data, w.opis, w.kwota, w.kategoria.nazwa) for w in wiersze
            ]