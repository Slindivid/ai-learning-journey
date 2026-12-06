from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import aktif_kullanici
from ..models import Durum, Gorev, Kullanici, Oncelik
from ..schemas import GorevCikti, GorevGuncelle, GorevListesi, GorevOlustur, Istatistik

router = APIRouter(prefix="/gorevler", tags=["Görevler"])

SIRALAMA = {
    "olusturma": Gorev.olusturma,
    "son_tarih": Gorev.son_tarih,
    "baslik": Gorev.baslik,
}


def gorev_bul(gorev_id: int, kullanici: Kullanici, db: Session) -> Gorev:
    """Görev yoksa VEYA başkasınınsa 404 döner (başkasının görevinin varlığını sızdırmamak için)."""
    gorev = db.get(Gorev, gorev_id)
    if gorev is None or gorev.sahip_id != kullanici.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Görev bulunamadı")
    return gorev


@router.post("", response_model=GorevCikti, status_code=status.HTTP_201_CREATED)
def olustur(veri: GorevOlustur, db: Session = Depends(get_db), k: Kullanici = Depends(aktif_kullanici)):
    gorev = Gorev(**veri.model_dump(), sahip_id=k.id)
    db.add(gorev)
    db.commit()
    db.refresh(gorev)
    return gorev


@router.get("", response_model=GorevListesi)
def listele(
    durum: Durum | None = None,
    oncelik: Oncelik | None = None,
    ara: str | None = Query(default=None, description="Başlıkta arama"),
    sirala: str = Query(default="olusturma", pattern="^-?(olusturma|son_tarih|baslik)$",
                        description="Başına '-' koyarsan azalan sıralar"),
    sayfa: int = Query(default=1, ge=1),
    boyut: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    k: Kullanici = Depends(aktif_kullanici),
):
    sorgu = select(Gorev).where(Gorev.sahip_id == k.id)
    if durum:
        sorgu = sorgu.where(Gorev.durum == durum)
    if oncelik:
        sorgu = sorgu.where(Gorev.oncelik == oncelik)
    if ara:
        sorgu = sorgu.where(Gorev.baslik.ilike(f"%{ara}%"))  # parametreli: SQL injection yok

    toplam = db.scalar(select(func.count()).select_from(sorgu.subquery()))

    kolon = SIRALAMA[sirala.lstrip("-")]
    sorgu = sorgu.order_by(kolon.desc() if sirala.startswith("-") else kolon.asc(), Gorev.id)
    kayitlar = db.scalars(sorgu.offset((sayfa - 1) * boyut).limit(boyut)).all()

    return GorevListesi(toplam=toplam, sayfa=sayfa, boyut=boyut, kayitlar=kayitlar)


@router.get("/istatistik", response_model=Istatistik)
def istatistik(db: Session = Depends(get_db), k: Kullanici = Depends(aktif_kullanici)):
    # SQL karşılığı: SELECT durum, COUNT(*) FROM gorevler WHERE sahip_id=? GROUP BY durum
    satirlar = db.execute(
        select(Gorev.durum, func.count()).where(Gorev.sahip_id == k.id).group_by(Gorev.durum)
    ).all()
    durumlar = {d.value: 0 for d in Durum} | {d.value: n for d, n in satirlar}
    geciken = db.scalar(
        select(func.count()).where(
            Gorev.sahip_id == k.id, Gorev.durum != Durum.bitti, Gorev.son_tarih < date.today()
        )
    )
    return Istatistik(toplam=sum(durumlar.values()), durumlara_gore=durumlar, geciken=geciken)


@router.get("/{gorev_id}", response_model=GorevCikti)
def getir(gorev_id: int, db: Session = Depends(get_db), k: Kullanici = Depends(aktif_kullanici)):
    return gorev_bul(gorev_id, k, db)


@router.patch("/{gorev_id}", response_model=GorevCikti)
def guncelle(gorev_id: int, veri: GorevGuncelle, db: Session = Depends(get_db),
             k: Kullanici = Depends(aktif_kullanici)):
    gorev = gorev_bul(gorev_id, k, db)
    for alan, deger in veri.model_dump(exclude_unset=True).items():
        setattr(gorev, alan, deger)
    db.commit()
    db.refresh(gorev)
    return gorev


@router.delete("/{gorev_id}", status_code=status.HTTP_204_NO_CONTENT)
def sil(gorev_id: int, db: Session = Depends(get_db), k: Kullanici = Depends(aktif_kullanici)):
    db.delete(gorev_bul(gorev_id, k, db))
    db.commit()
