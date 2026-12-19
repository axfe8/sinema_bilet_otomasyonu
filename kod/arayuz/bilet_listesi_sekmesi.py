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

from PyQt6.QtWidgets import (
    QComboBox, QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QWidget,
)

from modeller import GECERLI_BILET_TURLERI, bilet_olustur
from veritabani import VeriTabani

from arayuz.ortak import hata_yakala, onay_al, secili_satir_no, tablo_doldur, tablo_olustur


def _tarih(deger):
    return deger.strftime("%d.%m.%Y %H:%M") if deger else ""


class BiletListesiSekmesi(QWidget):
    def __init__(self, vt: VeriTabani, parent=None):
        super().__init__(parent)
        self.vt = vt
        self.biletler = []
        self.secili = None
        self._arayuz_kur()
        self.verileri_yenile()

    def _arayuz_kur(self):
        self.arama = QLineEdit(placeholderText="Müşteri adı, film adı veya koltuk no ara...")
        self.arama.textChanged.connect(self.verileri_yenile)
        temizle = QPushButton("Temizle")
        temizle.clicked.connect(self.arama.clear)
        arama_satiri = QHBoxLayout()
        arama_satiri.addWidget(self.arama, 1)
        arama_satiri.addWidget(temizle)

        self.tablo = tablo_olustur([
            "Bilet ID", "Film", "Salon", "Seans Tarihi", "Müşteri Adı",
            "Koltuk", "Bilet Türü", "Fiyat (TL)", "Satış Zamanı",
        ])
        self.tablo.itemSelectionChanged.connect(self._satir_secildi)
        self.ozet_etiket = QLabel("-")
        self.ozet_etiket.setStyleSheet("font-weight: bold;")

        kutu = QGroupBox("Düzenleme / İptal")
        form = QFormLayout(kutu)
        self.musteri = QLineEdit(maxLength=120)
        self.koltuk = QLineEdit(maxLength=10)
        self.tur = QComboBox()
        self.tur.addItems(GECERLI_BILET_TURLERI)
        form.addRow("Müşteri Adı", self.musteri)
        form.addRow("Koltuk No", self.koltuk)
        form.addRow("Bilet Türü", self.tur)
        butonlar = QHBoxLayout()
        for metin, slot in (("Güncelle", self._guncelle), ("Bileti İptal Et (Sil)", self._sil)):
            buton = QPushButton(metin)
            buton.clicked.connect(slot)
            butonlar.addWidget(buton)
        form.addRow(butonlar)

        duzen = QVBoxLayout(self)
        duzen.addLayout(arama_satiri)
        duzen.addWidget(self.tablo, 1)
        duzen.addWidget(self.ozet_etiket)
        duzen.addWidget(kutu)

    def verileri_yenile(self):
        with hata_yakala(self):
            self.biletler = self.vt.biletleri_listele(self.arama.text())
            onceki_id = self.secili.bilet_id if self.secili else None
            sira = next((i for i, b in enumerate(self.biletler) if b.bilet_id == onceki_id), None)
            tablo_doldur(
                self.tablo,
                [(
                    b.bilet_id, b.film_adi, b.salon_adi, _tarih(b.tarih_saat), b.musteri_adi,
                    b.koltuk_no, b.bilet_turu,
                    f"{b.kayitli_fiyat if b.kayitli_fiyat is not None else b.fiyat_hesapla():.2f}",
                    _tarih(b.satis_zamani),
                ) for b in self.biletler],
                sira,
            )
            if sira is None:
                self._temizle()
            else:
                self.secili = self.biletler[sira]
            ozet = self.vt.satis_ozeti_getir()
            self.ozet_etiket.setText(
                f"Toplam Satılan Bilet: {ozet['toplam_bilet']}  |  "
                f"Toplam Hasılat: {ozet['toplam_hasilat']:.2f} TL"
            )

    def _satir_secildi(self):
        satir = secili_satir_no(self.tablo)
        if satir is None:
            return
        self.secili = self.biletler[satir]
        self.musteri.setText(self.secili.musteri_adi)
        self.koltuk.setText(self.secili.koltuk_no)
        self.tur.setCurrentText(self.secili.bilet_turu)

    def _secim_kontrol(self):
        if self.secili is None:
            raise ValueError("Lütfen tablodan bir bilet seçin.")

    def _koltuk_kontrol(self, koltuk_no):
        """Salonda olmayan bir koltuk numarasının kaydedilmesini engeller."""
        seans = next(
            (s for s in self.vt.seanslari_listele() if s.seans_id == self.secili.seans_id), None
        )
        if seans is None:
            raise ValueError("Biletin seansı bulunamadı.")
        gecerli = {f"{chr(65 + i // 10)}{i % 10 + 1}" for i in range(seans.salon_kapasitesi)}
        if koltuk_no not in gecerli:
            raise ValueError(f"'{koltuk_no}' bu salonda olmayan bir koltuk.")

    def _guncelle(self):
        with hata_yakala(self):
            self._secim_kontrol()
            yeni = bilet_olustur(
                self.tur.currentText(),
                seans_id=self.secili.seans_id,
                musteri_adi=self.musteri.text(),
                koltuk_no=self.koltuk.text(),
                temel_fiyat=self.secili.temel_fiyat,
                bilet_id=self.secili.bilet_id,
            )
            if yeni.koltuk_no != self.secili.koltuk_no:
                self._koltuk_kontrol(yeni.koltuk_no)
            self.vt.bilet_guncelle(yeni)
            self.verileri_yenile()

    def _sil(self):
        with hata_yakala(self):
            self._secim_kontrol()
            if onay_al(self, f"{self.secili.musteri_adi} adına olan bilet iptal edilsin mi?"):
                self.vt.bilet_sil(self.secili.bilet_id)
                self.verileri_yenile()

    def _temizle(self):
        self.secili = None
        self.musteri.clear()
        self.koltuk.clear()
        self.tur.setCurrentIndex(0)
