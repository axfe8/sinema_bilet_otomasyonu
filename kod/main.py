# =============================================================================
# kod/main.py
# =============================================================================
# AMAÇ:
#   Sinema Bilet Otomasyonu uygulamasının ana giriş noktasıdır.
#
# İŞLEYİŞ:
#   1. PyQt6 QApplication nesnesini başlatır ve temel uygulama stilini ayarlar.
#   2. VeriTabani sınıfı üzerinden PostgreSQL bağlantısını kurar ve doğrular.
#   3. Bağlantı başarısız olursa (yanlış şifre, kapalı servis vb.) try/except
#      ile yakalayıp kullanıcıya QMessageBox hata penceresi gösterir ve çıkar.
#   4. Bağlantı başarılıysa AnaPencere (kod/arayuz/ana_pencere.py) penceresini
#      VeriTabani nesnesiyle başlatır ve gösterir.
#   5. Uygulama kapanırken veritabanı bağlantısını güvenli şekilde kapatır.
# =============================================================================
