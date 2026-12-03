# =============================================================================
# kod/veritabani.py
# =============================================================================
# AMAÇ:
#   PostgreSQL bağlantısını yöneten ve uygulamadaki tüm SQL CRUD işlemlerini
#   tek bir yerde toplayan VeriTabani erişim sınıfını içerir.
#
# KARŞILANAN PROJE KISITLARI:
#   - Tüm SQL işlemlerini toplayan ayrı bir veri tabanı erişim sınıfı (VeriTabani).
#   - Bağlantı, kısıt ihlali (ForeignKeyViolation, UniqueViolation) ve sorgu
#     hatalarında try/except + rollback ile güvenli hata yönetimi.
#
# İŞLEYİŞ:
#   1. Bağlantı Yönetimi:
#      - .env dosyasından (python-dotenv) DB_HOST, DB_PORT, DB_NAME, DB_USER,
#        DB_PASSWORD bilgilerini okur ve psycopg2 ile PostgreSQL'e bağlanır.
#      - baglanti_ac(), baglanti_kapat(), baglanti_test_et() metotlarını sağlar.
#   2. Film CRUD İşlemleri:
#      - filmleri_listele(arama_metni=None) -> list[Film]
#      - film_ekle(film: Film) -> int
#      - film_guncelle(film: Film) -> None
#      - film_sil(film_id: int) -> None
#   3. Salon CRUD İşlemleri:
#      - salonlari_listele() -> list[Salon]
#      - salon_ekle(salon: Salon) -> int
#      - salon_guncelle(salon: Salon) -> None
#      - salon_sil(salon_id: int) -> None
#   4. Seans CRUD İşlemleri:
#      - seanslari_listele() -> list[Seans] (filmler ve salonlar ile JOIN)
#      - seans_ekle(seans: Seans) -> int
#      - seans_guncelle(seans: Seans) -> None
#      - seans_sil(seans_id: int) -> None
#   5. Bilet CRUD İşlemleri:
#      - dolu_koltuklari_getir(seans_id: int) -> set[str]
#      - biletleri_listele(filtre=None) -> list[Bilet] (JOIN ile detaylı liste)
#      - bilet_ekle(bilet: Bilet) -> int
#      - bilet_guncelle(bilet: Bilet) -> None
#      - bilet_sil(bilet_id: int) -> None
# =============================================================================
