-- 1) COUNT + GROUP BY: Kategori başına kitap sayısı
SELECT c.ad, COUNT(k.id) AS kitap_sayisi
FROM kategoriler c
LEFT JOIN kitaplar k ON k.kategori_id = c.id
GROUP BY c.id
ORDER BY kitap_sayisi DESC;

-- 2) HAVING: En az 2 kez ödünç alınmış kitaplar
SELECT k.baslik, COUNT(*) AS odunc_sayisi
FROM odunc o
JOIN kitaplar k ON k.id = o.kitap_id
GROUP BY k.id
HAVING COUNT(*) >= 2;

-- 3) AVG / MIN / MAX: Kategori bazında sayfa istatistikleri
SELECT c.ad,
       ROUND(AVG(k.sayfa_sayisi), 1) AS ort_sayfa,
       MIN(k.sayfa_sayisi) AS en_kisa,
       MAX(k.sayfa_sayisi) AS en_uzun
FROM kitaplar k
JOIN kategoriler c ON c.id = k.kategori_id
GROUP BY c.id;

-- 4) Geç iade edilen işlemler (gün farkı)
SELECT u.ad_soyad, k.baslik,
       CAST(JULIANDAY(o.iade_tarihi) - JULIANDAY(o.son_tarih) AS INTEGER) AS gecikme_gun
FROM odunc o
JOIN uyeler u   ON u.id = o.uye_id
JOIN kitaplar k ON k.id = o.kitap_id
WHERE o.iade_tarihi > o.son_tarih;
