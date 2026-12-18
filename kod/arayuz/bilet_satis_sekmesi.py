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

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox, QFormLayout, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from modeller import GECERLI_BILET_TURLERI, bilet_olustur
from veritabani import VeriTabani

from arayuz.ortak import hata_yakala

KOLTUK_SAYISI_SATIRDA = 10
BOS, DOLU, SECILI = "#2e7d32", "#c62828", "#1565c0"


def _boya(buton, renk):
    buton.setStyleSheet(f"background-color: {renk}; color: white; font-weight: bold; padding: 8px;")


class BiletSatisSekmesi(QWidget):
    def __init__(self, vt: VeriTabani, parent=None):
        super().__init__(parent)
        self.vt = vt
        self.secili_koltuk = None
        self.koltuklar = {}
        self._arayuz_kur()
        self.verileri_yenile()

    def _arayuz_kur(self):
        duzen = QVBoxLayout(self)

        ust = QHBoxLayout()
        self.seans_combo = QComboBox()
        self.seans_combo.currentIndexChanged.connect(self._seans_degisti)
        yenile = QPushButton("Yenile")
        yenile.clicked.connect(self.verileri_yenile)
        ust.addWidget(QLabel("Seans:"))
        ust.addWidget(self.seans_combo, 1)
        ust.addWidget(yenile)
        duzen.addLayout(ust)

        orta = QHBoxLayout()
        duzen.addLayout(orta, 1)

        salon = QVBoxLayout()
        perde = QLabel("PERDE")
        perde.setAlignment(Qt.AlignmentFlag.AlignCenter)
        perde.setStyleSheet("background-color: #555; color: white; padding: 6px; letter-spacing: 8px;")
        salon.addWidget(perde)

        aciklama = QHBoxLayout()
        for metin, renk in (("Boş", BOS), ("Dolu", DOLU), ("Seçili", SECILI)):
            etiket = QLabel(f"■ {metin}")
            etiket.setStyleSheet(f"color: {renk}; font-weight: bold;")
            aciklama.addWidget(etiket)
        aciklama.addStretch()
        self.doluluk_etiket = QLabel("-")
        self.doluluk_etiket.setStyleSheet("font-weight: bold;")
        aciklama.addWidget(self.doluluk_etiket)
        salon.addLayout(aciklama)

        izgara_alani = QWidget()
        self.izgara = QGridLayout(izgara_alani)
        self.izgara.setAlignment(Qt.AlignmentFlag.AlignTop)
        kaydirma = QScrollArea()
        kaydirma.setWidgetResizable(True)
        kaydirma.setWidget(izgara_alani)
        salon.addWidget(kaydirma, 1)
        orta.addLayout(salon, 3)

        kutu = QGroupBox("Satış Formu")
        form = QFormLayout(kutu)
        self.musteri = QLineEdit(maxLength=120)
        self.tur = QComboBox()
        self.tur.addItems(GECERLI_BILET_TURLERI)
        self.tur.currentIndexChanged.connect(self._fiyat_guncelle)
        self.koltuk_etiket = QLabel("-")
        self.fiyat_etiket = QLabel("-")
        sat = QPushButton("Bilet Sat")
        sat.clicked.connect(self._bilet_sat)
        form.addRow("Müşteri Adı", self.musteri)
        form.addRow("Bilet Türü", self.tur)
        form.addRow("Seçili Koltuk", self.koltuk_etiket)
        form.addRow("Fiyat", self.fiyat_etiket)
        form.addRow(sat)
        orta.addWidget(kutu, 1)

    def verileri_yenile(self):
        with hata_yakala(self):
            onceki = self.seans_combo.currentData()
            seanslar = self.vt.seanslari_listele()
            self.seans_combo.blockSignals(True)
            self.seans_combo.clear()
            for seans in seanslar:
                self.seans_combo.addItem(str(seans), seans)
            sira = next(
                (i for i, s in enumerate(seanslar) if onceki and s.seans_id == onceki.seans_id), None
            )
            if sira is not None:
                self.seans_combo.setCurrentIndex(sira)
            else:
                self.secili_koltuk = None
            self.seans_combo.blockSignals(False)
            self._izgarayi_ciz()
            self._fiyat_guncelle()

    def _seans_degisti(self):
        self.secili_koltuk = None
        with hata_yakala(self):
            self._izgarayi_ciz()
            self._fiyat_guncelle()

    def _izgarayi_ciz(self):
        while self.izgara.count():
            eski = self.izgara.takeAt(0).widget()
            eski.hide()
            eski.deleteLater()
        self.koltuklar = {}

        seans = self.seans_combo.currentData()
        self.doluluk_etiket.setText("-")
        if seans is None:
            self.secili_koltuk = None
        else:
            dolu = self.vt.dolu_koltuklari_getir(seans.seans_id)
            toplam = seans.salon_kapasitesi
            self.doluluk_etiket.setText(
                f"Boş: {max(0, toplam - len(dolu))} | Dolu: {len(dolu)} | Toplam: {toplam}"
            )
            if self.secili_koltuk in dolu:
                self.secili_koltuk = None
            for i in range(seans.salon_kapasitesi):
                satir, sutun = divmod(i, KOLTUK_SAYISI_SATIRDA)
                koltuk_no = f"{chr(65 + satir)}{sutun + 1}"
                buton = QPushButton(koltuk_no)
                if koltuk_no in dolu:
                    buton.setEnabled(False)
                    _boya(buton, DOLU)
                else:
                    _boya(buton, SECILI if koltuk_no == self.secili_koltuk else BOS)
                    buton.clicked.connect(lambda _, k=koltuk_no: self._koltuk_sec(k))
                self.izgara.addWidget(buton, satir, sutun)
                self.koltuklar[koltuk_no] = buton
        self.koltuk_etiket.setText(self.secili_koltuk or "-")

    def _koltuk_sec(self, koltuk_no):
        if self.secili_koltuk in self.koltuklar:
            _boya(self.koltuklar[self.secili_koltuk], BOS)
        if koltuk_no == self.secili_koltuk:
            self.secili_koltuk = None
            self.koltuk_etiket.setText("-")
            return
        self.secili_koltuk = koltuk_no
        _boya(self.koltuklar[koltuk_no], SECILI)
        self.koltuk_etiket.setText(koltuk_no)

    def _fiyat_guncelle(self):
        seans = self.seans_combo.currentData()
        if seans is None:
            self.fiyat_etiket.setText("-")
            return
        with hata_yakala(self):
            bilet = bilet_olustur(
                self.tur.currentText(), seans.seans_id, "Önizleme", "A1", seans.temel_fiyat
            )
            self.fiyat_etiket.setText(f"{bilet.fiyat_hesapla():.2f} TL")

    def _bilet_sat(self):
        with hata_yakala(self):
            seans = self.seans_combo.currentData()
            if seans is None:
                raise ValueError("Lütfen bir seans seçin.")
            if self.secili_koltuk is None:
                raise ValueError("Lütfen bir koltuk seçin.")
            bilet = bilet_olustur(
                bilet_turu=self.tur.currentText(),
                seans_id=seans.seans_id,
                musteri_adi=self.musteri.text(),
                koltuk_no=self.secili_koltuk,
                temel_fiyat=seans.temel_fiyat,
            )
            try:
                self.vt.bilet_ekle(bilet)
            finally:
                # Koltuk başka yerden satılmış olsa da ızgara güncel kalır.
                self._izgarayi_ciz()
            self.musteri.clear()
            QMessageBox.information(
                self,
                "Bilet Satıldı",
                f"Film: {seans.film_adi}\nSalon: {seans.salon_adi}\n"
                f"Seans: {seans.tarih_saat:%d.%m.%Y %H:%M}\n{bilet}",
            )
