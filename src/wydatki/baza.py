from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

from wydatki.bledy import BladDanych, BladDuplikatu
from wydatki.modele import Transakcja


class Baza(DeclarativeBase):
    pass


class KategoriaDB(Baza):
    __tablename__ = "kategorie"

    id: Mapped[int] = mapped_column(primary_key=True)
    nazwa: Mapped[str] = mapped_column(unique=True)
    transakcje: Mapped[list["TransakcjaDB"]] = relationship(back_populates="kategoria")


class TransakcjaDB(Baza):
    __tablename__ = "transakcje"
    __table_args__ = (
        UniqueConstraint("data", "opis", "kwota", name="uq_transakcja"),
        CheckConstraint("kwota <> 0", name="ck_kwota_niezerowa"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[date]
    opis: Mapped[str]
    kwota: Mapped[float]
    kategoria_id: Mapped[int] = mapped_column(ForeignKey("kategorie.id"))
    kategoria: Mapped[KategoriaDB] = relationship(back_populates="transakcje")


class Repozytorium:
    """Zapisuje i odczytuje transakcje z bazy SQLite."""

    def __init__(self, url: str = "sqlite://"):
        self.engine = create_engine(url)
        Baza.metadata.create_all(self.engine)

    def zapisz(self, transakcje: list[Transakcja]) -> None:
        with Session(self.engine) as sesja:
            try:
                for t in transakcje:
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
                sesja.commit()
            except IntegrityError as e:
                sesja.rollback()
                if "UNIQUE" in str(e.orig).upper():
                    raise BladDuplikatu("Taka transakcja już istnieje w bazie") from e
                raise BladDanych(f"Niepoprawne dane: {e.orig}") from e

    def wczytaj(self) -> list[Transakcja]:
        with Session(self.engine) as sesja:
            wiersze = sesja.scalars(select(TransakcjaDB).order_by(TransakcjaDB.data)).all()
            return [
                Transakcja(w.data, w.opis, w.kwota, w.kategoria.nazwa) for w in wiersze
            ]