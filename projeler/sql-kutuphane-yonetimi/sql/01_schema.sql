-- =========================================================
-- Kütüphane Yönetim Sistemi - Veritabanı Şeması (SQLite)
-- =========================================================
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS odunc;
DROP TABLE IF EXISTS kitap_yazar;
DROP TABLE IF EXISTS kitaplar;
DROP TABLE IF EXISTS yazarlar;
DROP TABLE IF EXISTS kategoriler;
DROP TABLE IF EXISTS uyeler;

-- Kategoriler (1 kategori -> N kitap)
CREATE TABLE kategoriler (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    ad    TEXT NOT NULL UNIQUE
);

-- Yazarlar
CREATE TABLE yazarlar (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ad_soyad    TEXT NOT NULL,
    ulke        TEXT,
    dogum_yili  INTEGER CHECK (dogum_yili BETWEEN 1000 AND 2100)
);

-- Kitaplar
CREATE TABLE kitaplar (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    baslik        TEXT    NOT NULL,
    isbn          TEXT    UNIQUE,
    yayin_yili    INTEGER,
    sayfa_sayisi  INTEGER CHECK (sayfa_sayisi > 0),
    kategori_id   INTEGER REFERENCES kategoriler(id) ON DELETE SET NULL,
    stok          INTEGER NOT NULL DEFAULT 1 CHECK (stok >= 0)
);

-- Kitap <-> Yazar (N:N ilişki için ara tablo)
CREATE TABLE kitap_yazar (
    kitap_id  INTEGER NOT NULL REFERENCES kitaplar(id) ON DELETE CASCADE,
    yazar_id  INTEGER NOT NULL REFERENCES yazarlar(id) ON DELETE CASCADE,
    PRIMARY KEY (kitap_id, yazar_id)
);

-- Üyeler
CREATE TABLE uyeler (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ad_soyad    TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    kayit_tarihi DATE NOT NULL DEFAULT (DATE('now'))
);

-- Ödünç işlemleri
CREATE TABLE odunc (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    kitap_id      INTEGER NOT NULL REFERENCES kitaplar(id),
    uye_id        INTEGER NOT NULL REFERENCES uyeler(id),
    alis_tarihi   DATE NOT NULL,
    son_tarih     DATE NOT NULL,
    iade_tarihi   DATE,                       -- NULL = henüz iade edilmedi
    CHECK (son_tarih >= alis_tarihi)
);

-- Sık sorgulanan kolonlar için indeksler
CREATE INDEX idx_kitaplar_kategori ON kitaplar(kategori_id);
CREATE INDEX idx_odunc_uye        ON odunc(uye_id);
CREATE INDEX idx_odunc_kitap      ON odunc(kitap_id);
CREATE INDEX idx_odunc_iade       ON odunc(iade_tarihi);

-- ---------------------------------------------------------
-- TRIGGER: Ödünç verilince stok azalır, iade edilince artar
-- ---------------------------------------------------------
CREATE TRIGGER trg_odunc_ver
BEFORE INSERT ON odunc
BEGIN
    SELECT RAISE(ABORT, 'Stokta kitap yok')
    WHERE (SELECT stok FROM kitaplar WHERE id = NEW.kitap_id) <= 0
      AND NEW.iade_tarihi IS NULL;
END;

CREATE TRIGGER trg_odunc_stok_azalt
AFTER INSERT ON odunc
WHEN NEW.iade_tarihi IS NULL
BEGIN
    UPDATE kitaplar SET stok = stok - 1 WHERE id = NEW.kitap_id;
END;

CREATE TRIGGER trg_iade_stok_artir
AFTER UPDATE OF iade_tarihi ON odunc
WHEN OLD.iade_tarihi IS NULL AND NEW.iade_tarihi IS NOT NULL
BEGIN
    UPDATE kitaplar SET stok = stok + 1 WHERE id = NEW.kitap_id;
END;

-- ---------------------------------------------------------
-- VIEW: Şu an ödünçte olan kitaplar ve gecikme durumu
-- ---------------------------------------------------------
CREATE VIEW v_aktif_odunc AS
SELECT
    o.id                         AS odunc_id,
    u.ad_soyad                   AS uye,
    k.baslik                     AS kitap,
    o.alis_tarihi,
    o.son_tarih,
    CASE WHEN DATE('now') > o.son_tarih
         THEN CAST(JULIANDAY('now') - JULIANDAY(o.son_tarih) AS INTEGER)
         ELSE 0 END              AS gecikme_gun
FROM odunc o
JOIN uyeler   u ON u.id = o.uye_id
JOIN kitaplar k ON k.id = o.kitap_id
WHERE o.iade_tarihi IS NULL;
