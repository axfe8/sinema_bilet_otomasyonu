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

import sys
from pathlib import Path

KOD_DIZINI = str(Path(__file__).resolve().parent)
if KOD_DIZINI not in sys.path:
    sys.path.insert(0, KOD_DIZINI)

from PyQt6.QtWidgets import QApplication, QMessageBox

from arayuz.ana_pencere import AnaPencere
from veritabani import VeriTabani


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    try:
        vt = VeriTabani()
        vt.baglanti_test_et()
    except Exception as exc:
        QMessageBox.critical(None, "Bağlantı Hatası", str(exc))
        sys.exit(1)

    pencere = AnaPencere(vt)
    pencere.show()
    app.aboutToQuit.connect(vt.baglanti_kapat)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
