-- Örnek veriler
INSERT INTO kategoriler (ad) VALUES
 ('Roman'), ('Bilim'), ('Tarih'), ('Yazılım'), ('Felsefe');

INSERT INTO yazarlar (ad_soyad, ulke, dogum_yili) VALUES
 ('Sabahattin Ali',     'Türkiye', 1907),
 ('Orhan Pamuk',        'Türkiye', 1952),
 ('Yuval Noah Harari',  'İsrail',  1976),
 ('Stephen Hawking',    'İngiltere', 1942),
 ('Robert C. Martin',   'ABD',     1952),
 ('Andrew Hunt',        'ABD',     1964),
 ('David Thomas',       'İngiltere', 1956),
 ('Fyodor Dostoyevski', 'Rusya',   1821),
 ('Albert Camus',       'Fransa',  1913);

INSERT INTO kitaplar (baslik, isbn, yayin_yili, sayfa_sayisi, kategori_id, stok) VALUES
 ('Kürk Mantolu Madonna',        '9789753638029', 1943, 160, 1, 3),
 ('İçimizdeki Şeytan',           '9789753638036', 1940, 272, 1, 2),
 ('Masumiyet Müzesi',            '9789750816673', 2008, 592, 1, 1),
 ('Sapiens',                     '9786055029562', 2011, 412, 3, 4),
 ('Zamanın Kısa Tarihi',         '9789754034875', 1988, 256, 2, 2),
 ('Clean Code',                  '9780132350884', 2008, 464, 4, 2),
 ('The Pragmatic Programmer',    '9780201616224', 1999, 352, 4, 1),
 ('Suç ve Ceza',                 '9789754589023', 1866, 687, 1, 2),
 ('Yabancı',                     '9789750719325', 1942, 112, 5, 3),
 ('Homo Deus',                   '9786055029838', 2015, 448, 3, 1);

INSERT INTO kitap_yazar (kitap_id, yazar_id) VALUES
 (1,1),(2,1),(3,2),(4,3),(5,4),(6,5),(7,6),(7,7),(8,8),(9,9),(10,3);

INSERT INTO uyeler (ad_soyad, email, kayit_tarihi) VALUES
 ('Ayşe Yılmaz',  'ayse@ornek.com',  '2025-01-10'),
 ('Mehmet Demir', 'mehmet@ornek.com','2025-02-14'),
 ('Zeynep Kaya',  'zeynep@ornek.com','2025-03-01'),
 ('Can Öztürk',   'can@ornek.com',   '2025-05-20'),
 ('Elif Şahin',   'elif@ornek.com',  '2025-07-07');

-- İade edilmiş işlemler (stok etkilemez: iade_tarihi dolu)
INSERT INTO odunc (kitap_id, uye_id, alis_tarihi, son_tarih, iade_tarihi) VALUES
 (1, 1, '2025-03-01', '2025-03-15', '2025-03-12'),
 (4, 1, '2025-04-01', '2025-04-15', '2025-04-20'),
 (6, 2, '2025-04-10', '2025-04-24', '2025-04-22'),
 (8, 3, '2025-05-01', '2025-05-15', '2025-05-30'),
 (1, 4, '2025-06-01', '2025-06-15', '2025-06-10'),
 (4, 2, '2025-06-05', '2025-06-19', '2025-06-18'),
 (9, 5, '2025-08-01', '2025-08-15', '2025-08-14');

-- Aktif ödünçler (trigger stoktan düşer)
INSERT INTO odunc (kitap_id, uye_id, alis_tarihi, son_tarih) VALUES
 (3, 1, '2025-11-01', '2025-11-15'),
 (6, 3, DATE('now','-3 day'), DATE('now','+11 day')),
 (7, 4, '2025-10-01', '2025-10-15'),
 (4, 5, DATE('now','-1 day'), DATE('now','+13 day'));
