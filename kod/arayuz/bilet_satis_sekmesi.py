# =============================================================================
# kod/arayuz/bilet_satis_sekmesi.py
# =============================================================================
# AMAÇ:
#   Seans seçimi, görsel koltuk düzeni üzerinden boş koltuk seçimi, bilet
#   türüne göre otomatik fiyat hesaplama ve bilet satışı ekranıdır (QWidget).
#
# İŞLEYİŞ:
#   1. Seans Seçimi:
#      - QComboBox üzerinden aktif seansları (Film + Salon + Tarih/Saat) listeler.
#      - Seans seçildiğinde salon kapasitesine göre koltuk ızgarasını (A1, A2, ...)
#        dinamik olarak çizer ve VeriTabani.dolu_koltuklari_getir() ile dolu
#        koltukları kırmızı/devre dışı, boş koltukları yeşil/seçilebilir gösterir.
#   2. Bilet Bilgileri ve Polimorfik Fiyat Hesabı:
#      - Müşteri Adı girişi ve Bilet Türü seçimi (Tam / Ogrenci / VIP).
#      - bilet_olustur() fonksiyonu üzerinden ilgili sınıf (Bilet, OgrenciBileti,
#        VipBileti) kullanılarak fiyat_hesapla() sonucu ekranda anlık gösterilir.
#   3. Satış İşlemi:
#      - "Bilet Sat" butonuna basıldığında doğrulamalar yapılır, VeriTabani.bilet_ekle()
#        çağrılır, koltuk ızgarası yenilenir ve kullanıcıya bilet özeti gösterilir.
#   4. Hata Yönetimi:
#      - Boş müşteri adı, koltuk seçilmemesi veya aynı koltuğun çifte satışı
#        try/except ile yakalanıp QMessageBox ile bildirilir.
# =============================================================================
