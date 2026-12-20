"""VeriTabani sınıfı için gerçek PostgreSQL üzerinde entegrasyon testleri.

Çalıştırma (kök dizinden):
    python -m unittest discover -s kod -p "test_veritabani.py" -v

Testler yalnızca kendi eklediği kayıtları siler; örnek veriler bozulmaz.
"""

import unittest
import uuid
from datetime import datetime

from modeller import Film, Salon, Seans, bilet_olustur
from veritabani import VeriTabani


class VeriTabaniTestleri(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vt = VeriTabani()
        try:
            cls.vt.baglanti_test_et()
        except ConnectionError as exc:
            raise unittest.SkipTest(f"PostgreSQL bağlantısı kurulamadı: {exc}")

    @classmethod
    def tearDownClass(cls):
        cls.vt.baglanti_kapat()

    def setUp(self):
        # Silme sırası: bilet -> seans -> salon/film (yabancı anahtar kısıtları)
        self.biletler, self.seanslar, self.salonlar, self.filmler = [], [], [], []
        self.etiket = uuid.uuid4().hex[:8]

    def tearDown(self):
        for liste, silici in (
            (self.biletler, self.vt.bilet_sil),
            (self.seanslar, self.vt.seans_sil),
            (self.salonlar, self.vt.salon_sil),
            (self.filmler, self.vt.film_sil),
        ):
            for kayit_id in liste:
                try:
                    silici(kayit_id)
                except ValueError:
                    pass  # test içinde zaten silinmiş

    # ----- yardımcılar -----
    def _film(self, ad=None):
        film = Film(ad or f"TEST Film {self.etiket}", "Test", 100, "Test Yönetmen")
        self.filmler.append(self.vt.film_ekle(film))
        return film

    def _salon(self, kapasite=10):
        salon = Salon(f"TEST {self.etiket}", kapasite, "2D")
        self.salonlar.append(self.vt.salon_ekle(salon))
        return salon

    def _seans(self, film, salon, fiyat=100.0):
        seans = Seans(film.film_id, salon.salon_id, datetime(2031, 1, 1, 12, 0), fiyat)
        self.seanslar.append(self.vt.seans_ekle(seans))
        return seans

    def _bilet(self, seans, koltuk="A1", tur="Tam", musteri="Test Müşteri"):
        bilet = bilet_olustur(tur, seans.seans_id, musteri, koltuk, seans.temel_fiyat)
        self.biletler.append(self.vt.bilet_ekle(bilet))
        return bilet

    # ----- CRUD döngüleri -----
    def test_film_crud(self):
        film = self._film()
        self.assertIsNotNone(film.film_id)
        bulunan = [f for f in self.vt.filmleri_listele(self.etiket) if f.film_id == film.film_id]
        self.assertEqual(len(bulunan), 1)

        film.ad = f"TEST Güncel {self.etiket}"
        self.vt.film_guncelle(film)
        self.assertEqual(self.vt.filmleri_listele(film.ad)[0].ad, film.ad)

        self.vt.film_sil(film.film_id)
        self.assertEqual(self.vt.filmleri_listele(self.etiket), [])

    def test_salon_crud(self):
        salon = self._salon(kapasite=20)
        salon.kapasite = 25
        self.vt.salon_guncelle(salon)
        kayit = next(s for s in self.vt.salonlari_listele() if s.salon_id == salon.salon_id)
        self.assertEqual(kayit.kapasite, 25)

        self.vt.salon_sil(salon.salon_id)
        self.assertNotIn(salon.salon_id, [s.salon_id for s in self.vt.salonlari_listele()])

    def test_seans_crud(self):
        film, salon = self._film(), self._salon()
        seans = self._seans(film, salon, fiyat=150.0)
        kayit = next(s for s in self.vt.seanslari_listele() if s.seans_id == seans.seans_id)
        self.assertEqual(kayit.film_adi, film.ad)
        self.assertEqual(kayit.salon_adi, salon.ad)
        self.assertEqual(kayit.salon_kapasitesi, 10)

        seans.temel_fiyat = 175.0
        self.vt.seans_guncelle(seans)
        kayit = next(s for s in self.vt.seanslari_listele() if s.seans_id == seans.seans_id)
        self.assertEqual(kayit.temel_fiyat, 175.0)

        self.vt.seans_sil(seans.seans_id)
        self.assertNotIn(seans.seans_id, [s.seans_id for s in self.vt.seanslari_listele()])

    def test_bilet_crud_ve_polimorfik_fiyat(self):
        seans = self._seans(self._film(), self._salon(), fiyat=200.0)
        bilet = self._bilet(seans, "B3", "Ogrenci")
        self.assertIn("B3", self.vt.dolu_koltuklari_getir(seans.seans_id))

        kayit = next(b for b in self.vt.biletleri_listele(self.etiket) if b.bilet_id == bilet.bilet_id)
        self.assertEqual(kayit.bilet_turu, "Ogrenci")
        self.assertEqual(kayit.kayitli_fiyat, 150.0)

        yeni = bilet_olustur("VIP", seans.seans_id, "Yeni Ad", "B4", 200.0, bilet_id=bilet.bilet_id)
        self.vt.bilet_guncelle(yeni)
        kayit = next(b for b in self.vt.biletleri_listele("Yeni Ad") if b.bilet_id == bilet.bilet_id)
        self.assertEqual((kayit.koltuk_no, kayit.bilet_turu, kayit.kayitli_fiyat), ("B4", "VIP", 300.0))

        self.vt.bilet_sil(bilet.bilet_id)
        self.assertNotIn("B4", self.vt.dolu_koltuklari_getir(seans.seans_id))

    # ----- satış özeti -----
    def test_satis_ozeti(self):
        onceki = self.vt.satis_ozeti_getir()
        self.assertEqual(set(onceki), {"toplam_bilet", "toplam_hasilat"})
        self.assertIsInstance(onceki["toplam_bilet"], int)
        self.assertIsInstance(onceki["toplam_hasilat"], float)

        seans = self._seans(self._film(), self._salon(), fiyat=100.0)
        self._bilet(seans, "A1", "Tam")      # 100.00
        self._bilet(seans, "A2", "Ogrenci")  # 75.00
        sonraki = self.vt.satis_ozeti_getir()
        self.assertEqual(sonraki["toplam_bilet"], onceki["toplam_bilet"] + 2)
        self.assertAlmostEqual(sonraki["toplam_hasilat"], onceki["toplam_hasilat"] + 175.0, places=2)

    # ----- kısıt ihlalleri -----
    def test_ayni_koltuga_ikinci_bilet_value_error(self):
        seans = self._seans(self._film(), self._salon())
        self._bilet(seans, "A1")
        with self.assertRaises(ValueError):
            self.vt.bilet_ekle(bilet_olustur("Tam", seans.seans_id, "Başka Kişi", "A1", 100.0))
        # Hata sonrası bağlantı kullanılabilir kalmalı (rollback)
        self.assertIn("A1", self.vt.dolu_koltuklari_getir(seans.seans_id))

    def test_seansi_olan_filmi_silme_value_error(self):
        film, salon = self._film(), self._salon()
        self._seans(film, salon)
        with self.assertRaises(ValueError):
            self.vt.film_sil(film.film_id)

    def test_ayni_salon_ayni_saatte_seans_cakismasi(self):
        film, salon = self._film(), self._salon()
        self._seans(film, salon)
        with self.assertRaises(ValueError):
            self.vt.seans_ekle(Seans(film.film_id, salon.salon_id, datetime(2031, 1, 1, 12, 0), 90.0))

    def test_olmayan_kayit_silme_value_error(self):
        with self.assertRaises(ValueError):
            self.vt.film_sil(999999999)


if __name__ == "__main__":
    unittest.main()
