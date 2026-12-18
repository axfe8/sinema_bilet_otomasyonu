# =============================================================================
# kod/test_modeller.py
# =============================================================================
# AMAÇ:
#   kod/modeller.py içindeki Film, Salon, Seans, Bilet, OgrenciBileti,
#   VipBileti sınıflarının kapsülleme (@property doğrulama), normalizasyon,
#   kalıtım ve polimorfik fiyat hesaplama davranışlarını doğrular.
# =============================================================================

import sys
import unittest
from datetime import datetime
from decimal import Decimal
from pathlib import Path

KOD_DIZINI = str(Path(__file__).resolve().parent)
if KOD_DIZINI not in sys.path:
    sys.path.insert(0, KOD_DIZINI)

from modeller import (
    Bilet,
    Film,
    OgrenciBileti,
    Salon,
    Seans,
    VipBileti,
    bilet_olustur,
)


class TestFilm(unittest.TestCase):
    def test_gecerli_film(self):
        film = Film("  Inception  ", "Bilim Kurgu", 148, "Christopher Nolan", "13+", None)
        self.assertEqual(film.ad, "Inception")
        self.assertEqual(film.sure_dk, 148)
        self.assertEqual(film.aciklama, "")
        self.assertIn("Inception", str(film))

    def test_bos_alanlar_hata_verir(self):
        with self.assertRaises(ValueError):
            Film("   ", "Dram", 120, "Yönetmen")
        with self.assertRaises(ValueError):
            Film("Film", "", 120, "Yönetmen")
        with self.assertRaises(ValueError):
            Film("Film", "Dram", 120, "")

    def test_gecersiz_sure_hata_verir(self):
        for gecersiz in (0, -5, True):
            with self.assertRaises(ValueError):
                Film("Film", "Dram", gecersiz, "Yönetmen")


class TestSalon(unittest.TestCase):
    def test_gecerli_salon(self):
        salon = Salon("Salon 1", 30, "IMAX", salon_id=1)
        self.assertEqual(salon.salon_id, 1)
        self.assertEqual(salon.kapasite, 30)
        self.assertEqual(salon.salon_tipi, "IMAX")

    def test_gecersiz_tip_ve_kapasite(self):
        with self.assertRaises(ValueError):
            Salon("Salon 1", 0, "2D")
        with self.assertRaises(ValueError):
            Salon("Salon 1", 30, "4DX")


class TestSeans(unittest.TestCase):
    def test_tarih_ve_decimal_donusumu(self):
        seans = Seans(1, 2, "2026-12-05 14:00:00", Decimal("200.50"))
        self.assertIsInstance(seans.tarih_saat, datetime)
        self.assertEqual(seans.temel_fiyat, 200.5)

    def test_gecersiz_fiyat_ve_tarih(self):
        with self.assertRaises(ValueError):
            Seans(1, 2, "2026-12-05 14:00:00", 0)
        with self.assertRaises(ValueError):
            Seans(1, 2, "gecersiz-tarih", 200.0)


class TestBiletVeKalitim(unittest.TestCase):
    def test_kalitim_ve_polimorfik_fiyat(self):
        tam = bilet_olustur("Tam", 1, "Ali", " a1 ", 200)
        ogrenci = bilet_olustur("Ogrenci", 1, "Ayşe", "a2", 200)
        vip = bilet_olustur("VIP", 1, "Mehmet", "b3", 200)

        self.assertIsInstance(tam, Bilet)
        self.assertIsInstance(ogrenci, Bilet)
        self.assertIsInstance(ogrenci, OgrenciBileti)
        self.assertIsInstance(vip, Bilet)
        self.assertIsInstance(vip, VipBileti)

        self.assertEqual(tam.koltuk_no, "A1")
        self.assertEqual(vip.koltuk_no, "B3")
        self.assertEqual(tam.fiyat_hesapla(), 200.0)
        self.assertEqual(ogrenci.fiyat_hesapla(), 150.0)
        self.assertEqual(vip.fiyat_hesapla(), 300.0)

    def test_bilet_turu_salt_okunur(self):
        bilet = bilet_olustur("Ogrenci", 1, "Ayşe", "A2", 200)
        self.assertEqual(bilet.bilet_turu, "Ogrenci")
        with self.assertRaises(AttributeError):
            bilet.bilet_turu = "VIP"

    def test_gecersiz_bilet_verileri(self):
        with self.assertRaises(ValueError):
            bilet_olustur("Bilinmeyen", 1, "Ali", "A1", 200)
        with self.assertRaises(ValueError):
            bilet_olustur("Tam", 1, "   ", "A1", 200)
        with self.assertRaises(ValueError):
            bilet_olustur("Tam", 1, "Ali", "A1", -10)


if __name__ == "__main__":
    unittest.main()
