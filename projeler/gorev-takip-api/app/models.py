"""ORM modelleri: Python sınıfları <-> veritabanı tabloları."""
import enum
from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Durum(str, enum.Enum):
    yapilacak = "yapilacak"
    devam = "devam"
    bitti = "bitti"


class Oncelik(str, enum.Enum):
    dusuk = "dusuk"
    orta = "orta"
    yuksek = "yuksek"


def simdi() -> datetime:
    return datetime.now(timezone.utc)


class Kullanici(Base):
    __tablename__ = "kullanicilar"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    ad: Mapped[str] = mapped_column(String(100))
    sifre_hash: Mapped[str] = mapped_column(String(255))
    olusturma: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=simdi)

    # 1 kullanıcı -> N görev. Kullanıcı silinirse görevleri de silinir.
    gorevler: Mapped[list["Gorev"]] = relationship(
        back_populates="sahip", cascade="all, delete-orphan"
    )


class Gorev(Base):
    __tablename__ = "gorevler"

    id: Mapped[int] = mapped_column(primary_key=True)
    baslik: Mapped[str] = mapped_column(String(200))
    aciklama: Mapped[str | None] = mapped_column(Text)
    durum: Mapped[Durum] = mapped_column(Enum(Durum), default=Durum.yapilacak, index=True)
    oncelik: Mapped[Oncelik] = mapped_column(Enum(Oncelik), default=Oncelik.orta)
    son_tarih: Mapped[date | None] = mapped_column(Date)
    olusturma: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=simdi)
    guncelleme: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=simdi, onupdate=simdi
    )
    sahip_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id", ondelete="CASCADE"), index=True)

    sahip: Mapped[Kullanici] = relationship(back_populates="gorevler")
