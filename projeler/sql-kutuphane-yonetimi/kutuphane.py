"""Kütüphane Yönetim Sistemi - Python + SQLite arayüzü.

Kullanım:
    python kutuphane.py kur                 # veritabanını oluştur + örnek veri
    python kutuphane.py sorgu queries/02_join.sql
    python kutuphane.py aktif               # ödünçteki kitaplar
    python kutuphane.py odunc 5 2           # 5 no'lu kitabı 2 no'lu üyeye ver
    python kutuphane.py iade 3              # 3 no'lu ödünç işlemini iade et
"""
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

KOK = Path(__file__).parent
DB_YOLU = KOK / "kutuphane.db"


def baglan(db_yolu=DB_YOLU) -> sqlite3.Connection:
    conn = sqlite3.connect(db_yolu)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def kur(conn: sqlite3.Connection) -> None:
    """Şemayı ve örnek verileri yükler."""
    for dosya in ("01_schema.sql", "02_seed.sql"):
        conn.executescript((KOK / "sql" / dosya).read_text(encoding="utf-8"))
    conn.commit()


def odunc_ver(conn, kitap_id: int, uye_id: int, gun: int = 14) -> int:
    """Kitabı üyeye ödünç verir. Stok yoksa trigger hata fırlatır."""
    bugun = date.today()
    cur = conn.execute(
        "INSERT INTO odunc (kitap_id, uye_id, alis_tarihi, son_tarih) VALUES (?, ?, ?, ?)",
        (kitap_id, uye_id, bugun.isoformat(), (bugun + timedelta(days=gun)).isoformat()),
    )
    conn.commit()
    return cur.lastrowid


def iade_et(conn, odunc_id: int) -> None:
    cur = conn.execute(
        "UPDATE odunc SET iade_tarihi = ? WHERE id = ? AND iade_tarihi IS NULL",
        (date.today().isoformat(), odunc_id),
    )
    if cur.rowcount == 0:
        raise ValueError(f"{odunc_id} no'lu aktif ödünç bulunamadı")
    conn.commit()


def sql_dosyasi_calistir(conn, yol: str) -> None:
    """Dosyadaki her sorguyu çalıştırıp sonucu tablo olarak yazdırır."""
    metin = Path(yol).read_text(encoding="utf-8")
    for parca in metin.split(";"):
        satirlar = [s for s in parca.strip().splitlines() if not s.strip().startswith("--")]
        sorgu = "\n".join(satirlar).strip()
        if not sorgu:
            continue
        baslik = next((s for s in parca.strip().splitlines() if s.startswith("--")), "")
        print(f"\n{baslik}")
        tablo_yazdir(conn.execute(sorgu))


def tablo_yazdir(cursor) -> None:
    satirlar = cursor.fetchall()
    if not satirlar:
        print("(sonuç yok)")
        return
    kolonlar = satirlar[0].keys()
    genislik = [max(len(str(k)), *(len(str(r[k])) for r in satirlar)) for k in kolonlar]
    print(" | ".join(str(k).ljust(g) for k, g in zip(kolonlar, genislik)))
    print("-+-".join("-" * g for g in genislik))
    for r in satirlar:
        print(" | ".join(str(r[k]).ljust(g) for k, g in zip(kolonlar, genislik)))


def main(argv: list[str]) -> None:
    if not argv:
        print(__doc__)
        return
    komut, *arg = argv
    conn = baglan()
    try:
        if komut == "kur":
            kur(conn)
            print(f"Veritabanı hazır: {DB_YOLU}")
        elif komut == "sorgu":
            sql_dosyasi_calistir(conn, arg[0])
        elif komut == "aktif":
            tablo_yazdir(conn.execute("SELECT * FROM v_aktif_odunc"))
        elif komut == "odunc":
            oid = odunc_ver(conn, int(arg[0]), int(arg[1]))
            print(f"Ödünç verildi, işlem no: {oid}")
        elif komut == "iade":
            iade_et(conn, int(arg[0]))
            print("İade alındı.")
        else:
            print(__doc__)
    except sqlite3.IntegrityError as e:
        print(f"Hata: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    main(sys.argv[1:])
