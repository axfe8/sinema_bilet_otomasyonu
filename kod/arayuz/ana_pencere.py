# =============================================================================
# kod/arayuz/ana_pencere.py
# =============================================================================
# AMAÇ:
#   Uygulamanın ana penceresini (QMainWindow) ve 4 farklı ekranı barındıran
#   sekme yapısını (QTabWidget) yönetir.
#
# KARŞILANAN PROJE KISITLARI:
#   - En az 3 pencere/sekme gereksinimini 4 sekme ile karşılar.
#
# İŞLEYİŞ:
#   1. VeriTabani nesnesini parametre olarak alır ve tüm sekmelere aktarır.
#   2. QTabWidget içinde şu 4 sekmeyi oluşturur:
#      - Film Yönetimi (FilmSekmesi)
#      - Salon ve Seans Yönetimi (SalonSeansSekmesi)
#      - Bilet Satış (BiletSatisSekmesi)
#      - Satılan Biletler (BiletListesiSekmesi)
#   3. Sekmeler arası geçişte (currentChanged sinyali) ilgili sekmenin
#      verilerini güncelleyerek tüm ekranların senkronize kalmasını sağlar
#      (ör. yeni eklenen film veya seans diğer sekmelerde anında görünür).
#   4. Durum çubuğunda (QStatusBar) veritabanı bağlantı durumunu ve son
#      işlem bilgisini gösterir.
# =============================================================================

from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import QLabel, QMainWindow, QTabWidget

from veritabani import VeriTabani

from arayuz.bilet_listesi_sekmesi import BiletListesiSekmesi
from arayuz.bilet_satis_sekmesi import BiletSatisSekmesi
from arayuz.film_sekmesi import FilmSekmesi
from arayuz.salon_seans_sekmesi import SalonSeansSekmesi


class AnaPencere(QMainWindow):
    def __init__(self, vt: VeriTabani):
        super().__init__()
        self.setWindowTitle("Sinema Bilet Otomasyonu")
        self.setMinimumSize(1100, 700)

        self.sekmeler = QTabWidget()
        for sinif, baslik in (
            (FilmSekmesi, "Film Yönetimi"),
            (SalonSeansSekmesi, "Salon ve Seans Yönetimi"),
            (BiletSatisSekmesi, "Bilet Satış"),
            (BiletListesiSekmesi, "Satılan Biletler"),
        ):
            self.sekmeler.addTab(sinif(vt), baslik)
        self.sekmeler.currentChanged.connect(self._sekme_degisti)
        self.setCentralWidget(self.sekmeler)
        self.statusBar().addPermanentWidget(QLabel(f"Bağlı: {vt.baglanti_bilgisi}"))
        QShortcut(QKeySequence("F5"), self).activated.connect(self._f5_yenile)

    def _sekme_degisti(self, sira):
        self.sekmeler.widget(sira).verileri_yenile()

    def _f5_yenile(self):
        self.sekmeler.currentWidget().verileri_yenile()
        self.statusBar().showMessage("Veriler yenilendi", 3000)
