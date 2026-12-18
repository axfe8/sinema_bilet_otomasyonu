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

from PyQt6.QtCore import QDateTime, Qt
from PyQt6.QtWidgets import (
    QComboBox, QDateTimeEdit, QDoubleSpinBox, QFormLayout, QGroupBox, QHBoxLayout,
    QLineEdit, QPushButton, QSpinBox, QSplitter, QVBoxLayout, QWidget,
)

from modeller import Salon, Seans
from veritabani import VeriTabani

from arayuz.ortak import hata_yakala, onay_al, secili_satir_no, tablo_doldur, tablo_olustur


def _buton_satiri(islemler):
    satir = QHBoxLayout()
    for metin, slot in islemler:
        buton = QPushButton(metin)
        buton.clicked.connect(slot)
        satir.addWidget(buton)
    return satir


def _combo_doldur(combo, ogeler):
    """(metin, id) listesini yükler, mümkünse önceki seçimi korur."""
    onceki = combo.currentData()
    combo.clear()
    for metin, veri in ogeler:
        combo.addItem(metin, veri)
    sira = combo.findData(onceki)
    if sira >= 0:
        combo.setCurrentIndex(sira)


class SalonSeansSekmesi(QWidget):
    def __init__(self, vt: VeriTabani, parent=None):
        super().__init__(parent)
        self.vt = vt
        self.salonlar = []
        self.seanslar = []
        self.salon_id = None
        self.seans_id = None

        bolucu = QSplitter(Qt.Orientation.Horizontal)
        bolucu.addWidget(self._salon_bolumu())
        bolucu.addWidget(self._seans_bolumu())
        bolucu.setSizes([450, 650])
        QVBoxLayout(self).addWidget(bolucu)
        self.verileri_yenile()

    # ----- arayüz -----
    def _salon_bolumu(self):
        kutu = QGroupBox("Salon Yönetimi")
        self.salon_ad = QLineEdit(maxLength=50)
        self.kapasite = QSpinBox(minimum=1, maximum=260, value=30)
        self.kapasite.setToolTip("En fazla 260 koltuk (A1-Z10)")
        self.tip = QComboBox()
        self.tip.addItems(Salon.GECERLI_TIPLER)
        self.salon_tablo = tablo_olustur(["ID", "Salon Adı", "Kapasite", "Tip"])
        self.salon_tablo.itemSelectionChanged.connect(self._salon_secildi)

        form = QFormLayout()
        form.addRow("Salon Adı", self.salon_ad)
        form.addRow("Kapasite", self.kapasite)
        form.addRow("Salon Tipi", self.tip)

        duzen = QVBoxLayout(kutu)
        duzen.addLayout(form)
        duzen.addLayout(_buton_satiri((
            ("Ekle", self._salon_ekle), ("Güncelle", self._salon_guncelle),
            ("Sil", self._salon_sil), ("Temizle", self._salon_temizle),
        )))
        duzen.addWidget(self.salon_tablo)
        return kutu

    def _seans_bolumu(self):
        kutu = QGroupBox("Seans Yönetimi")
        self.film_combo = QComboBox()
        self.salon_combo = QComboBox()
        self.tarih = QDateTimeEdit(QDateTime.currentDateTime())
        self.tarih.setCalendarPopup(True)
        self.tarih.setDisplayFormat("dd.MM.yyyy HH:mm")
        self.fiyat = QDoubleSpinBox(minimum=1.0, maximum=10000.0, value=200.0)
        self.fiyat.setSuffix(" TL")
        self.seans_tablo = tablo_olustur(["ID", "Film", "Salon", "Tarih / Saat", "Temel Fiyat (TL)"])
        self.seans_tablo.itemSelectionChanged.connect(self._seans_secildi)

        form = QFormLayout()
        form.addRow("Film", self.film_combo)
        form.addRow("Salon", self.salon_combo)
        form.addRow("Tarih / Saat", self.tarih)
        form.addRow("Temel Fiyat", self.fiyat)

        duzen = QVBoxLayout(kutu)
        duzen.addLayout(form)
        duzen.addLayout(_buton_satiri((
            ("Ekle", self._seans_ekle), ("Güncelle", self._seans_guncelle),
            ("Sil", self._seans_sil), ("Temizle", self._seans_temizle),
        )))
        duzen.addWidget(self.seans_tablo)
        return kutu

    # ----- yenileme -----
    def verileri_yenile(self):
        with hata_yakala(self):
            _combo_doldur(self.film_combo, [(f.ad, f.film_id) for f in self.vt.filmleri_listele()])
            self._salonlari_yenile()
            self._seanslari_yenile()

    def _salonlari_yenile(self):
        self.salonlar = self.vt.salonlari_listele()
        idler = [s.salon_id for s in self.salonlar]
        if self.salon_id not in idler:
            self.salon_id = None
        tablo_doldur(
            self.salon_tablo,
            [(s.salon_id, s.ad, s.kapasite, s.salon_tipi) for s in self.salonlar],
            idler.index(self.salon_id) if self.salon_id else None,
        )
        _combo_doldur(self.salon_combo, [(s.ad, s.salon_id) for s in self.salonlar])

    def _seanslari_yenile(self):
        self.seanslar = self.vt.seanslari_listele()
        idler = [s.seans_id for s in self.seanslar]
        if self.seans_id not in idler:
            self.seans_id = None
        tablo_doldur(
            self.seans_tablo,
            [(s.seans_id, s.film_adi, s.salon_adi, s.tarih_saat.strftime("%d.%m.%Y %H:%M"),
              f"{s.temel_fiyat:.2f}") for s in self.seanslar],
            idler.index(self.seans_id) if self.seans_id else None,
        )

    # ----- salon işlemleri -----
    def _salon_secildi(self):
        satir = secili_satir_no(self.salon_tablo)
        if satir is None:
            return
        salon = self.salonlar[satir]
        self.salon_id = salon.salon_id
        self.salon_ad.setText(salon.ad)
        self.kapasite.setValue(salon.kapasite)
        self.tip.setCurrentText(salon.salon_tipi)

    def _formdan_salon(self, salon_id=None):
        return Salon(self.salon_ad.text(), self.kapasite.value(), self.tip.currentText(), salon_id)

    def _salon_secim_kontrol(self):
        if self.salon_id is None:
            raise ValueError("Lütfen tablodan bir salon seçin.")

    def _salon_ekle(self):
        with hata_yakala(self):
            self.vt.salon_ekle(self._formdan_salon())
            self._salon_temizle()
            self.verileri_yenile()

    def _salon_guncelle(self):
        with hata_yakala(self):
            self._salon_secim_kontrol()
            self.vt.salon_guncelle(self._formdan_salon(self.salon_id))
            self.verileri_yenile()

    def _salon_sil(self):
        with hata_yakala(self):
            self._salon_secim_kontrol()
            if onay_al(self, "Seçili salon silinsin mi?"):
                self.vt.salon_sil(self.salon_id)
                self._salon_temizle()
                self.verileri_yenile()

    def _salon_temizle(self):
        self.salon_id = None
        self.salon_tablo.clearSelection()
        self.salon_ad.clear()
        self.kapasite.setValue(30)
        self.tip.setCurrentIndex(0)

    # ----- seans işlemleri -----
    def _seans_secildi(self):
        satir = secili_satir_no(self.seans_tablo)
        if satir is None:
            return
        seans = self.seanslar[satir]
        self.seans_id = seans.seans_id
        self.film_combo.setCurrentIndex(self.film_combo.findData(seans.film_id))
        self.salon_combo.setCurrentIndex(self.salon_combo.findData(seans.salon_id))
        t = seans.tarih_saat
        self.tarih.setDateTime(QDateTime(t.year, t.month, t.day, t.hour, t.minute, t.second))
        self.fiyat.setValue(seans.temel_fiyat)

    def _formdan_seans(self, seans_id=None):
        if self.film_combo.currentData() is None or self.salon_combo.currentData() is None:
            raise ValueError("Seans için önce en az bir film ve bir salon ekleyin.")
        # Saniyeler sıfırlanır; yoksa aynı dakikadaki çakışma yakalanmaz.
        tarih = self.tarih.dateTime().toPyDateTime().replace(second=0, microsecond=0)
        return Seans(
            film_id=self.film_combo.currentData(),
            salon_id=self.salon_combo.currentData(),
            tarih_saat=tarih,
            temel_fiyat=self.fiyat.value(),
            seans_id=seans_id,
        )

    def _seans_secim_kontrol(self):
        if self.seans_id is None:
            raise ValueError("Lütfen tablodan bir seans seçin.")

    def _seans_ekle(self):
        with hata_yakala(self):
            self.vt.seans_ekle(self._formdan_seans())
            self._seans_temizle()
            self.verileri_yenile()

    def _seans_guncelle(self):
        with hata_yakala(self):
            self._seans_secim_kontrol()
            self.vt.seans_guncelle(self._formdan_seans(self.seans_id))
            self.verileri_yenile()

    def _seans_sil(self):
        with hata_yakala(self):
            self._seans_secim_kontrol()
            if onay_al(self, "Seçili seans silinsin mi?"):
                self.vt.seans_sil(self.seans_id)
                self._seans_temizle()
                self.verileri_yenile()

    def _seans_temizle(self):
        self.seans_id = None
        self.seans_tablo.clearSelection()
        self.film_combo.setCurrentIndex(0)
        self.salon_combo.setCurrentIndex(0)
        self.tarih.setDateTime(QDateTime.currentDateTime())
        self.fiyat.setValue(200.0)
