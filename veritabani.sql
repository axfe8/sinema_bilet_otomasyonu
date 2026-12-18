-- =============================================================================
-- Sinema Bilet Otomasyonu - PostgreSQL Veritabanı Şeması ve Temel Sorgular
-- =============================================================================

-- 0. Veritabanı Oluşturma (Tek başına çalıştırılır, ardından \c sinema_bilet)
-- CREATE DATABASE sinema_bilet WITH ENCODING = 'UTF8';

-- =============================================================================
-- 1. TABLO OLUŞTURMA (CREATE TABLE)
-- =============================================================================

CREATE TABLE IF NOT EXISTS filmler (
    film_id SERIAL PRIMARY KEY,
    ad VARCHAR(150) NOT NULL,
    tur VARCHAR(80) NOT NULL,
    sure_dk INTEGER NOT NULL CHECK (sure_dk > 0),
    yonetmen VARCHAR(120) NOT NULL,
    yas_siniri VARCHAR(20) NOT NULL DEFAULT 'Genel İzleyici',
    aciklama TEXT
);

CREATE TABLE IF NOT EXISTS salonlar (
    salon_id SERIAL PRIMARY KEY,
    ad VARCHAR(50) NOT NULL UNIQUE,
    kapasite INTEGER NOT NULL CHECK (kapasite > 0),
    salon_tipi VARCHAR(20) NOT NULL CHECK (salon_tipi IN ('2D', '3D', 'IMAX', 'VIP'))
);

CREATE TABLE IF NOT EXISTS seanslar (
    seans_id SERIAL PRIMARY KEY,
    film_id INTEGER NOT NULL REFERENCES filmler(film_id) ON DELETE RESTRICT,
    salon_id INTEGER NOT NULL REFERENCES salonlar(salon_id) ON DELETE RESTRICT,
    tarih_saat TIMESTAMP NOT NULL,
    temel_fiyat NUMERIC(10, 2) NOT NULL CHECK (temel_fiyat > 0),
    CONSTRAINT uq_salon_tarih_saat UNIQUE (salon_id, tarih_saat)
);

CREATE TABLE IF NOT EXISTS biletler (
    bilet_id SERIAL PRIMARY KEY,
    seans_id INTEGER NOT NULL REFERENCES seanslar(seans_id) ON DELETE RESTRICT,
    musteri_adi VARCHAR(120) NOT NULL,
    koltuk_no VARCHAR(10) NOT NULL,
    bilet_turu VARCHAR(20) NOT NULL CHECK (bilet_turu IN ('Tam', 'Ogrenci', 'VIP')),
    fiyat NUMERIC(10, 2) NOT NULL CHECK (fiyat >= 0),
    satis_zamani TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_seans_koltuk UNIQUE (seans_id, koltuk_no)
);

-- =============================================================================
-- 2. ÖRNEK VERİLER (INSERT)
-- =============================================================================

INSERT INTO filmler (ad, tur, sure_dk, yonetmen, yas_siniri, aciklama) VALUES
('Inception', 'Bilim Kurgu', 148, 'Christopher Nolan', '13+', 'Rüyalar içinde bilgi çalan bir ekibin hikayesi.'),
('Interstellar', 'Bilim Kurgu', 169, 'Christopher Nolan', '10+', 'İnsanlığın geleceği için uzayda yeni bir yaşam alanı arayışı.'),
('The Godfather', 'Suç / Dram', 175, 'Francis Ford Coppola', '18+', 'Corleone ailesinin güç mücadelesi.'),
('Spider-Man: Into the Spider-Verse', 'Animasyon', 117, 'Bob Persichetti', 'Genel İzleyici', 'Farklı evrenlerden gelen Örümcek Adamların buluşması.');

INSERT INTO salonlar (ad, kapasite, salon_tipi) VALUES
('Salon 1', 30, '2D'),
('Salon 2', 40, 'IMAX'),
('Salon 3', 20, 'VIP');

INSERT INTO seanslar (film_id, salon_id, tarih_saat, temel_fiyat) VALUES
(1, 1, '2026-12-05 14:00:00', 200.00),
(2, 2, '2026-12-05 17:30:00', 280.00),
(3, 3, '2026-12-05 20:00:00', 320.00),
(4, 1, '2026-12-06 13:00:00', 200.00);

INSERT INTO biletler (seans_id, musteri_adi, koltuk_no, bilet_turu, fiyat) VALUES
(1, 'Ahmet Yılmaz', 'A1', 'Tam', 200.00),
(1, 'Ayşe Demir', 'A2', 'Ogrenci', 150.00),
(2, 'Mehmet Kaya', 'B3', 'VIP', 420.00),
(3, 'Zeynep Çelik', 'A4', 'Tam', 320.00);

-- =============================================================================
-- 3. UYGULAMANIN KULLANDIĞI TEMEL SORGULAR (CRUD)
-- =============================================================================

-- --- FİLMLER ---
-- Listeleme:
-- SELECT film_id, ad, tur, sure_dk, yonetmen, yas_siniri, aciklama FROM filmler ORDER BY film_id;

-- Arama:
-- SELECT film_id, ad, tur, sure_dk, yonetmen, yas_siniri, aciklama
-- FROM filmler WHERE ad ILIKE '%Inception%' OR tur ILIKE '%Bilim%' ORDER BY film_id;

-- Ekleme:
-- INSERT INTO filmler (ad, tur, sure_dk, yonetmen, yas_siniri, aciklama)
-- VALUES ('Dune', 'Bilim Kurgu', 155, 'Denis Villeneuve', '13+', 'Arrakis gezegenindeki mücadele.')
-- RETURNING film_id;

-- Güncelleme:
-- UPDATE filmler SET ad = 'Inception (IMAX)', tur = 'Bilim Kurgu', sure_dk = 148,
-- yonetmen = 'Christopher Nolan', yas_siniri = '13+', aciklama = 'Güncellenmiş açıklama'
-- WHERE film_id = 1;

-- Silme:
-- DELETE FROM filmler WHERE film_id = 1;

-- --- SALONLAR ---
-- Listeleme:
-- SELECT salon_id, ad, kapasite, salon_tipi FROM salonlar ORDER BY salon_id;

-- Ekleme:
-- INSERT INTO salonlar (ad, kapasite, salon_tipi) VALUES ('Salon 4', 35, '3D') RETURNING salon_id;

-- Güncelleme:
-- UPDATE salonlar SET ad = 'Salon 4', kapasite = 40, salon_tipi = '3D' WHERE salon_id = 4;

-- Silme:
-- DELETE FROM salonlar WHERE salon_id = 4;

-- --- SEANSLAR ---
-- Film ve Salon adlarıyla birlikte listeleme (JOIN):
-- SELECT s.seans_id, s.film_id, f.ad AS film_adi, s.salon_id, sl.ad AS salon_adi,
--        sl.kapasite, s.tarih_saat, s.temel_fiyat
-- FROM seanslar s
-- JOIN filmler f ON s.film_id = f.film_id
-- JOIN salonlar sl ON s.salon_id = sl.salon_id
-- ORDER BY s.tarih_saat;

-- Ekleme:
-- INSERT INTO seanslar (film_id, salon_id, tarih_saat, temel_fiyat)
-- VALUES (1, 2, '2026-12-07 19:00:00', 250.00) RETURNING seans_id;

-- Güncelleme:
-- UPDATE seanslar SET film_id = 1, salon_id = 2, tarih_saat = '2026-12-07 20:00:00', temel_fiyat = 260.00
-- WHERE seans_id = 1;

-- Silme:
-- DELETE FROM seanslar WHERE seans_id = 1;

-- --- BİLETLER ---
-- Detaylı bilet listeleme (JOIN):
-- SELECT b.bilet_id, b.seans_id, f.ad AS film_adi, sl.ad AS salon_adi, s.tarih_saat,
--        b.musteri_adi, b.koltuk_no, b.bilet_turu, b.fiyat, b.satis_zamani
-- FROM biletler b
-- JOIN seanslar s ON b.seans_id = s.seans_id
-- JOIN filmler f ON s.film_id = f.film_id
-- JOIN salonlar sl ON s.salon_id = sl.salon_id
-- ORDER BY b.satis_zamani DESC;

-- Belirli bir seanstaki dolu koltukları getirme:
-- SELECT koltuk_no FROM biletler WHERE seans_id = 1;

-- Bilet satışı (Ekleme):
-- INSERT INTO biletler (seans_id, musteri_adi, koltuk_no, bilet_turu, fiyat)
-- VALUES (1, 'Can Arslan', 'B1', 'Tam', 200.00) RETURNING bilet_id;

-- Bilet güncelleme:
-- UPDATE biletler SET musteri_adi = 'Can Arslan', koltuk_no = 'B2', bilet_turu = 'VIP', fiyat = 300.00
-- WHERE bilet_id = 1;

-- Bilet iptali (Silme):
-- DELETE FROM biletler WHERE bilet_id = 1;

-- Satış özeti (Toplam bilet sayısı ve toplam hasılat):
-- SELECT COUNT(*), COALESCE(SUM(fiyat), 0) FROM biletler;
