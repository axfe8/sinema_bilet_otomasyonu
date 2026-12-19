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

from PyQt6.QtWidgets import (
    QComboBox, QHeaderView, QFormLayout, QGroupBox, QHBoxLayout, QLineEdit, QPushButton,
    QSpinBox, QTextEdit, QVBoxLayout, QWidget,
)

from modeller import Film
from veritabani import VeriTabani

from arayuz.ortak import (
    buton_stille, durum_bildir, hata_yakala, onay_al, secili_satir_no, tablo_doldur, tablo_olustur,
)

YAS_SINIRLARI = ("Genel İzleyici", "7+", "10+", "13+", "16+", "18+")


class FilmSekmesi(QWidget):
    def __init__(self, vt: VeriTabani, parent=None):
        super().__init__(parent)
        self.vt = vt
        self.filmler = []
        self.secili_id = None
        self._arayuz_kur()
        self.verileri_yenile()

    def _arayuz_kur(self):
        self.arama = QLineEdit(placeholderText="Film adı, tür veya yönetmen ara...")
        self.arama.textChanged.connect(self.verileri_yenile)

        self.tablo = tablo_olustur(
            ["ID", "Film Adı", "Tür", "Süre (dk)", "Yönetmen", "Yaş Sınırı", "Açıklama"]
        )
        self.tablo.itemSelectionChanged.connect(self._satir_secildi)
        baslik = self.tablo.horizontalHeader()
        for sutun in (0, 3):
            baslik.setSectionResizeMode(sutun, QHeaderView.ResizeMode.ResizeToContents)
        for sutun in (1, 6):
            baslik.setSectionResizeMode(sutun, QHeaderView.ResizeMode.Stretch)

        self.ad = QLineEdit(maxLength=150)
        self.tur = QLineEdit(maxLength=80)
        self.sure = QSpinBox(minimum=1, maximum=600, value=120)
        self.yonetmen = QLineEdit(maxLength=120)
        self.yas = QComboBox()
        self.yas.addItems(YAS_SINIRLARI)
        self.aciklama = QTextEdit()
        self.aciklama.setMaximumHeight(70)

        kutu = QGroupBox("Film Bilgileri")
        form = QFormLayout(kutu)
        for etiket, alan in (
            ("Ad", self.ad), ("Tür", self.tur), ("Süre (dk)", self.sure),
            ("Yönetmen", self.yonetmen), ("Yaş Sınırı", self.yas), ("Açıklama", self.aciklama),
        ):
            form.addRow(etiket, alan)

        butonlar = QHBoxLayout()
        for metin, slot, tur in (
            ("Ekle", self._ekle, "ekle"), ("Güncelle", self._guncelle, "guncelle"),
            ("Sil", self._sil, "sil"), ("Temizle", self._temizle, "temizle"),
        ):
            buton = QPushButton(metin)
            buton_stille(buton, tur)
            buton.clicked.connect(slot)
            butonlar.addWidget(buton)
        form.addRow(butonlar)

        duzen = QVBoxLayout(self)
        duzen.addWidget(self.arama)
        duzen.addWidget(self.tablo, 1)
        duzen.addWidget(kutu)

    def verileri_yenile(self):
        with hata_yakala(self):
            self.filmler = self.vt.filmleri_listele(self.arama.text())
            idler = [f.film_id for f in self.filmler]
            if self.secili_id not in idler:
                self.secili_id = None
            tablo_doldur(
                self.tablo,
                [(f.film_id, f.ad, f.tur, f.sure_dk, f.yonetmen, f.yas_siniri, f.aciklama)
                 for f in self.filmler],
                idler.index(self.secili_id) if self.secili_id else None,
            )

    def _satir_secildi(self):
        satir = secili_satir_no(self.tablo)
        if satir is None:
            return
        film = self.filmler[satir]
        self.secili_id = film.film_id
        self.ad.setText(film.ad)
        self.tur.setText(film.tur)
        self.sure.setValue(film.sure_dk)
        self.yonetmen.setText(film.yonetmen)
        if self.yas.findText(film.yas_siniri) < 0:
            self.yas.addItem(film.yas_siniri)
        self.yas.setCurrentText(film.yas_siniri)
        self.aciklama.setPlainText(film.aciklama)

    def _formdan_film(self, film_id=None):
        return Film(
            ad=self.ad.text(),
            tur=self.tur.text(),
            sure_dk=self.sure.value(),
            yonetmen=self.yonetmen.text(),
            yas_siniri=self.yas.currentText(),
            aciklama=self.aciklama.toPlainText(),
            film_id=film_id,
        )

    def _secim_kontrol(self):
        if self.secili_id is None:
            raise ValueError("Lütfen tablodan bir film seçin.")

    def _ekle(self):
        with hata_yakala(self):
            film = self._formdan_film()
            self.vt.film_ekle(film)
            self._temizle()
            self.verileri_yenile()
            durum_bildir(self, f"Film eklendi: {film.ad}")

    def _guncelle(self):
        with hata_yakala(self):
            self._secim_kontrol()
            self.vt.film_guncelle(self._formdan_film(self.secili_id))
            self.verileri_yenile()
            durum_bildir(self, "Film güncellendi")

    def _sil(self):
        with hata_yakala(self):
            self._secim_kontrol()
            if onay_al(self, "Seçili film silinsin mi?"):
                self.vt.film_sil(self.secili_id)
                self._temizle()
                self.verileri_yenile()
                durum_bildir(self, "Film silindi")

    def _temizle(self):
        self.secili_id = None
        self.tablo.clearSelection()
        for alan in (self.ad, self.tur, self.yonetmen, self.aciklama):
            alan.clear()
        self.sure.setValue(120)
        self.yas.setCurrentIndex(0)
