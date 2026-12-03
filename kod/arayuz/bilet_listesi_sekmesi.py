# =============================================================================
# kod/arayuz/bilet_listesi_sekmesi.py
# =============================================================================
# AMAÇ:
#   Satılmış biletlerin listelenmesi, filtrelenmesi, güncellenmesi ve iptal
#   edilmesi (silinmesi) işlemlerini yürüten PyQt6 ekranıdır (QWidget).
#
# İŞLEYİŞ:
#   1. Listeleme ve Filtreleme:
#      - QTableWidget üzerinde bilet ID, film adı, salon, tarih/saat, müşteri adı,
#        koltuk no, bilet türü, fiyat ve satış zamanı sütunlarını gösterir.
#      - Müşteri adı veya film adına göre arama/filtreleme yapar.
#   2. Güncelleme İşlemi:
#      - Seçili biletin müşteri adı, koltuk numarası veya bilet türü form
#        üzerinden düzenlenebilir; bilet türü değiştiğinde fiyat ilgili
#        Bilet/OgrenciBileti/VipBileti sınıfıyla yeniden hesaplanır ve
#        VeriTabani.bilet_guncelle() ile kaydedilir.
#   3. İptal (Silme) İşlemi:
#      - Onay penceresi sonrası VeriTabani.bilet_sil() ile bilet iptal edilir
#        ve ilgili koltuk tekrar boşa çıkar.
#   4. Hata Yönetimi:
#      - Geçersiz koltuk/müşteri girişi veya dolu koltuğa taşıma hatası
#        (UniqueViolation) try/except ile yakalanıp QMessageBox ile bildirilir.
# =============================================================================
