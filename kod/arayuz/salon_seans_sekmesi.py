# =============================================================================
# kod/arayuz/salon_seans_sekmesi.py
# =============================================================================
# AMAÇ:
#   Sinema salonları ve film seanslarının yönetimini (CRUD) sağlayan PyQt6
#   ekranıdır (QWidget).
#
# İŞLEYİŞ:
#   1. Salon Yönetimi Bölümü:
#      - Salon Adı, Kapasite ve Salon Tipi (2D / 3D / IMAX / VIP) form alanları.
#      - Salonları QTableWidget içinde listeleme, ekleme, güncelleme ve silme.
#   2. Seans Yönetimi Bölümü:
#      - Mevcut filmleri ve salonları QComboBox listelerinden seçme.
#      - QDateTimeEdit ile seans tarih/saati ve QDoubleSpinBox ile temel fiyat girme.
#      - Seansları (film adı, salon adı, tarih/saat, temel fiyat) tabloda listeleme,
#        ekleme, güncelleme ve silme.
#   3. Senkronizasyon ve Hata Yönetimi:
#      - verileri_yenile() metodu çağrıldığında film/salon combo listeleri ve
#        tablolar güncel verilerle yenilenir.
#      - Aynı salonda aynı saatte seans çakışması (UniqueViolation) veya
#        satılmış bileti olan seansı silme (ForeignKeyViolation) hataları
#        try/except ile yakalanıp QMessageBox ile bildirilir.
# =============================================================================
