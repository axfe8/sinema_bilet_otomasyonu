"""Sekmelerin ortak kullandığı küçük yardımcılar."""

from contextlib import contextmanager

from PyQt6.QtWidgets import QAbstractItemView, QHeaderView, QMessageBox, QTableWidget, QTableWidgetItem


@contextmanager
def hata_yakala(pencere):
    """Blok içindeki hataları Türkçe bir mesaj kutusuyla gösterir."""
    try:
        yield
    except ValueError as exc:
        QMessageBox.warning(pencere, "Uyarı", str(exc))
    except ConnectionError as exc:
        QMessageBox.critical(pencere, "Bağlantı Hatası", str(exc))
    except RuntimeError as exc:
        QMessageBox.critical(pencere, "Veritabanı Hatası", str(exc))
    except Exception as exc:
        QMessageBox.critical(pencere, "Beklenmeyen Hata", f"Beklenmeyen bir hata oluştu:\n{exc}")


def onay_al(pencere, mesaj):
    cevap = QMessageBox.question(
        pencere,
        "Onay",
        mesaj,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )
    return cevap == QMessageBox.StandardButton.Yes


def tablo_olustur(basliklar):
    tablo = QTableWidget(0, len(basliklar))
    tablo.setHorizontalHeaderLabels(basliklar)
    tablo.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    tablo.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    tablo.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    tablo.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    tablo.verticalHeader().setVisible(False)
    return tablo


def tablo_doldur(tablo, satirlar, secili_satir=None):
    """Tabloyu yeniden doldurur; sinyaller kapalı olduğu için form alanları ezilmez."""
    tablo.blockSignals(True)
    tablo.clearSelection()
    tablo.setRowCount(len(satirlar))
    for i, satir in enumerate(satirlar):
        for j, deger in enumerate(satir):
            tablo.setItem(i, j, QTableWidgetItem(str(deger)))
    if secili_satir is None:
        tablo.setCurrentCell(-1, -1)
    else:
        tablo.selectRow(secili_satir)
    tablo.blockSignals(False)


def secili_satir_no(tablo):
    satirlar = tablo.selectionModel().selectedRows()
    return satirlar[0].row() if satirlar else None


def durum_bildir(widget, mesaj, sure_ms=4000):
    """Ana pencerenin durum çubuğunda kısa bir bilgi mesajı gösterir."""
    pencere = widget.window()
    if hasattr(pencere, "statusBar"):
        pencere.statusBar().showMessage(mesaj, sure_ms)


BUTON_RENKLERI = {
    "ekle": "#2e7d32",
    "guncelle": "#1565c0",
    "sil": "#c62828",
    "temizle": "#546e7a",
}


def buton_stille(buton, tur):
    """Butona işlem türüne göre sade, beyaz yazılı bir renk uygular."""
    renk = BUTON_RENKLERI[tur]
    buton.setStyleSheet(
        f"QPushButton {{ background-color: {renk}; color: white; "
        f"font-weight: bold; padding: 6px 14px; border-radius: 3px; }}"
        f"QPushButton:hover {{ background-color: {renk}; border: 1px solid white; }}"
    )
