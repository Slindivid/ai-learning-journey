-- 1) SELECT, WHERE, ORDER BY, LIMIT
-- 2000'den sonra yayımlanan kitaplar, yeniden eskiye
SELECT baslik, yayin_yili FROM kitaplar
WHERE yayin_yili > 2000
ORDER BY yayin_yili DESC;

-- 2) LIKE ile arama: başlığında "Kod" ya da "Code" geçenler
SELECT baslik FROM kitaplar
WHERE baslik LIKE '%Code%' OR baslik LIKE '%Kod%';

-- 3) BETWEEN ve IN
SELECT baslik, sayfa_sayisi FROM kitaplar
WHERE sayfa_sayisi BETWEEN 200 AND 450
  AND kategori_id IN (1, 4);

-- 4) En uzun 3 kitap
SELECT baslik, sayfa_sayisi FROM kitaplar
ORDER BY sayfa_sayisi DESC
LIMIT 3;
