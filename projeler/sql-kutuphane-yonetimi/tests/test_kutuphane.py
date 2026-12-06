import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import kutuphane as k  # noqa: E402


@pytest.fixture
def conn():
    c = k.baglan(":memory:")
    k.kur(c)
    yield c
    c.close()


def stok(conn, kitap_id):
    return conn.execute("SELECT stok FROM kitaplar WHERE id=?", (kitap_id,)).fetchone()[0]


def test_seed_yuklendi(conn):
    assert conn.execute("SELECT COUNT(*) FROM kitaplar").fetchone()[0] == 10
    assert conn.execute("SELECT COUNT(*) FROM uyeler").fetchone()[0] == 5


def test_odunc_stok_azaltir_iade_artirir(conn):
    once = stok(conn, 9)
    oid = k.odunc_ver(conn, 9, 1)
    assert stok(conn, 9) == once - 1
    k.iade_et(conn, oid)
    assert stok(conn, 9) == once


def test_stok_yoksa_hata(conn):
    # Kitap 3 (stok 1) seed'de zaten ödünçte -> stok 0
    assert stok(conn, 3) == 0
    with pytest.raises(sqlite3.IntegrityError, match="Stokta kitap yok"):
        k.odunc_ver(conn, 3, 2)


def test_iki_kez_iade_edilemez(conn):
    oid = k.odunc_ver(conn, 1, 2)
    k.iade_et(conn, oid)
    with pytest.raises(ValueError):
        k.iade_et(conn, oid)


def test_ayni_email_reddedilir(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO uyeler (ad_soyad, email) VALUES ('X', 'ayse@ornek.com')")


def test_view_geciken_odunc(conn):
    gecikenler = conn.execute("SELECT kitap FROM v_aktif_odunc WHERE gecikme_gun > 0").fetchall()
    assert {r[0] for r in gecikenler} == {"Masumiyet Müzesi", "The Pragmatic Programmer"}


@pytest.mark.parametrize("dosya", sorted((Path(k.KOK) / "queries").glob("*.sql")))
def test_tum_sorgular_calisir(conn, dosya, capsys):
    k.sql_dosyasi_calistir(conn, dosya)
    assert "Error" not in capsys.readouterr().out
