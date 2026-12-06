-- 1) Alt sorgu (subquery): Ortalamadan uzun kitaplar
SELECT baslik, sayfa_sayisi FROM kitaplar
WHERE sayfa_sayisi > (SELECT AVG(sayfa_sayisi) FROM kitaplar);

-- 2) CTE (WITH): Her üyenin toplam ödünç sayısı ve en aktif üye
WITH uye_istatistik AS (
    SELECT uye_id, COUNT(*) AS toplam
    FROM odunc
    GROUP BY uye_id
)
SELECT u.ad_soyad, s.toplam
FROM uye_istatistik s
JOIN uyeler u ON u.id = s.uye_id
ORDER BY s.toplam DESC;

-- 3) Window function: Kategori içinde sayfa sayısına göre sıralama
SELECT c.ad AS kategori, k.baslik, k.sayfa_sayisi,
       RANK() OVER (PARTITION BY k.kategori_id ORDER BY k.sayfa_sayisi DESC) AS sira
FROM kitaplar k
JOIN kategoriler c ON c.id = k.kategori_id;

-- 4) Window function: Aylık ödünç sayısı ve kümülatif toplam
SELECT ay, adet,
       SUM(adet) OVER (ORDER BY ay) AS kumulatif
FROM (
    SELECT STRFTIME('%Y-%m', alis_tarihi) AS ay, COUNT(*) AS adet
    FROM odunc
    GROUP BY ay
);

-- 5) VIEW kullanımı: Geciken aktif ödünçler
SELECT * FROM v_aktif_odunc WHERE gecikme_gun > 0;

-- 6) EXISTS: En az bir kitabı geç iade etmiş üyeler
SELECT ad_soyad FROM uyeler u
WHERE EXISTS (
    SELECT 1 FROM odunc o
    WHERE o.uye_id = u.id AND o.iade_tarihi > o.son_tarih
);
