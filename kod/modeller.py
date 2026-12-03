# =============================================================================
# kod/modeller.py
# =============================================================================
# AMAÇ:
#   Sinema bilet otomasyonunun GUI dışındaki nesne yönelimli (OOP) veri
#   modellerini, kapsülleme/doğrulama kurallarını ve bilet türleri arasındaki
#   kalıtım (inheritance) yapısını barındırır.
#
# KARŞILANAN PROJE KISITLARI:
#   - GUI hariç 6 sınıf tanımlar (VeriTabani ile birlikte toplam 7 sınıf;
#     grup projesi alt sınırı: 5).
#   - Her sınıfta __init__ metodu ve @property / setter kapsüllemesi bulunur.
#   - Bilet -> OgrenciBileti ve Bilet -> VipBileti kalıtım ilişkisi kurulur.
#   - Geçersiz kullanıcı girdilerinde açıklayıcı ValueError fırlatılır.
#
# İŞLEYİŞ VE SINIFLAR:
#   1. Film:
#      - Alanlar: film_id, ad, tur, sure_dk, yonetmen, yas_siniri, aciklama.
#      - Doğrulamalar: ad/tur/yonetmen boş olamaz; sure_dk > 0 tam sayı olmalı.
#   2. Salon:
#      - Sabit: GECERLI_TIPLER = ("2D", "3D", "IMAX", "VIP").
#      - Alanlar: salon_id, ad, kapasite, salon_tipi.
#      - Doğrulamalar: ad boş olamaz, kapasite > 0, salon_tipi geçerli listede olmalı.
#   3. Seans:
#      - Alanlar: seans_id, film_id, salon_id, tarih_saat, temel_fiyat
#        (+ JOIN gösterimi için opsiyonel film_adi, salon_adi, salon_kapasitesi).
#      - Doğrulamalar: film_id > 0, salon_id > 0, temel_fiyat > 0, geçerli tarih_saat.
#   4. Bilet (Ebeveyn Sınıf - Tam Bilet):
#      - Alanlar: bilet_id, seans_id, musteri_adi, koltuk_no, temel_fiyat, satis_zamani.
#      - Doğrulamalar: seans_id > 0, musteri_adi/koltuk_no boş olamaz, temel_fiyat >= 0.
#      - Metot: fiyat_hesapla() -> temel_fiyat * 1.00 (Tam bilet).
#   5. OgrenciBileti(Bilet) (Çocuk Sınıf):
#      - Bilet sınıfından türer; fiyat_hesapla() metodunu %25 indirimle (0.75x) ezer.
#   6. VipBileti(Bilet) (Çocuk Sınıf):
#      - Bilet sınıfından türer; fiyat_hesapla() metodunu %50 ek ücretle (1.50x) ezer.
#   7. bilet_olustur(bilet_turu, ...):
#      - Seçilen bilet türüne göre Bilet, OgrenciBileti veya VipBileti nesnesi döndürür.
# =============================================================================
