-- 1) INNER JOIN: Kitap + kategori adı
SELECT k.baslik, c.ad AS kategori
FROM kitaplar k
JOIN kategoriler c ON c.id = k.kategori_id;

-- 2) N:N JOIN: Kitaplar ve yazarları (birden fazla yazar tek satırda)
SELECT k.baslik, GROUP_CONCAT(y.ad_soyad, ', ') AS yazarlar
FROM kitaplar k
JOIN kitap_yazar ky ON ky.kitap_id = k.id
JOIN yazarlar   y  ON y.id = ky.yazar_id
GROUP BY k.id
ORDER BY k.baslik;

-- 3) LEFT JOIN: Hiç ödünç alınmamış kitaplar
SELECT k.baslik
FROM kitaplar k
LEFT JOIN odunc o ON o.kitap_id = k.id
WHERE o.id IS NULL;

-- 4) Üye bazında ödünç geçmişi
SELECT u.ad_soyad, k.baslik, o.alis_tarihi, o.iade_tarihi
FROM odunc o
JOIN uyeler u   ON u.id = o.uye_id
JOIN kitaplar k ON k.id = o.kitap_id
ORDER BY u.ad_soyad, o.alis_tarihi;
