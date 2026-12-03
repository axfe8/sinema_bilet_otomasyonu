# =============================================================================
# kod/arayuz/film_sekmesi.py
# =============================================================================
# AMAÇ:
#   Filmler üzerinde tüm CRUD (ekle, listele, güncelle, sil) ve arama
#   işlemlerinin yapıldığı PyQt6 ekranıdır (QWidget).
#
# İŞLEYİŞ:
#   1. Form Alanları:
#      - Film Adı, Tür, Süre (dk), Yönetmen, Yaş Sınırı, Açıklama girişleri.
#   2. Tablo ve Arama:
#      - QTableWidget üzerinde kayıtlı tüm filmleri listeler.
#      - Arama kutusu ile film adı veya türüne göre anlık filtreleme yapar.
#      - Tablodan bir satır seçildiğinde bilgileri form alanlarına doldurur.
#   3. CRUD Butonları:
#      - Ekle: Form girdileriyle Film nesnesi oluşturur ve VeriTabani.film_ekle() çağırır.
#      - Güncelle: Seçili filmin bilgilerini günceller.
#      - Sil: Onay penceresi sonrası VeriTabani.film_sil() çağırır.
#      - Temizle: Form alanlarını ve seçimi sıfırlar.
#   4. Hata Yönetimi:
#      - Model doğrulama hataları (ValueError) ve veritabanı kısıt hataları
#        (ör. aktif seansı olan filmi silme) try/except ile yakalanıp
#        QMessageBox ile kullanıcıya bildirilir.
# =============================================================================
