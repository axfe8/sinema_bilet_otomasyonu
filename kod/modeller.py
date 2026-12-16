# =============================================================================
# kod/modeller.py
# =============================================================================
# AMAÇ:
#   Sinema bilet otomasyonunun GUI dışındaki nesne yönelimli (OOP) veri
#   modellerini, kapsülleme/doğrulama kurallarını ve bilet türleri arasındaki
#   kalıtım (inheritance) yapısını barındırır.
#
# KARŞILANAN PROJE KISITLARI:
#   - GUI hariç 6 sınıf tanımlar (VeriTabani ile birlikte toplam 7 sınıf;
#     grup projesi alt sınırı: 5).
#   - Her sınıfta __init__ metodu ve @property / setter kapsüllemesi bulunur.
#   - Bilet -> OgrenciBileti ve Bilet -> VipBileti kalıtım ilişkisi kurulur.
#   - Geçersiz kullanıcı girdilerinde açıklayıcı ValueError fırlatılır.
# =============================================================================

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional, Union

SayiTipi = Union[int, float, Decimal]

GECERLI_BILET_TURLERI = ("Tam", "Ogrenci", "VIP")


def _zorunlu_metin(deger: str, alan_adi: str) -> str:
    if not isinstance(deger, str) or not deger.strip():
        raise ValueError(f"{alan_adi} boş bırakılamaz.")
    return deger.strip()


def _pozitif_tam_sayi(deger: int, alan_adi: str) -> int:
    if isinstance(deger, bool) or not isinstance(deger, int) or deger <= 0:
        raise ValueError(f"{alan_adi} 0'dan büyük bir tam sayı olmalıdır.")
    return deger


def _sayiya_cevir(deger: SayiTipi, alan_adi: str, sifir_izinli: bool = False) -> float:
    if isinstance(deger, bool):
        raise ValueError(f"{alan_adi} geçerli bir sayı olmalıdır.")
    try:
        sayi = float(deger)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{alan_adi} geçerli bir sayı olmalıdır.") from exc
    if sifir_izinli:
        if sayi < 0:
            raise ValueError(f"{alan_adi} negatif olamaz.")
    else:
        if sayi <= 0:
            raise ValueError(f"{alan_adi} 0'dan büyük olmalıdır.")
    return round(sayi, 2)


def _tarih_saat_cevir(deger: Union[datetime, str], alan_adi: str) -> datetime:
    if isinstance(deger, datetime):
        return deger
    if isinstance(deger, str):
        metin = deger.strip()
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S"):
            try:
                return datetime.strptime(metin, fmt)
            except ValueError:
                continue
        try:
            return datetime.fromisoformat(metin)
        except ValueError as exc:
            raise ValueError(f"{alan_adi} geçerli bir tarih/saat formatında olmalıdır.") from exc
    raise ValueError(f"{alan_adi} datetime nesnesi veya geçerli tarih metni olmalıdır.")


class Film:
    """Sinema sistemindeki bir filmi temsil eden model sınıfı."""

    def __init__(
        self,
        ad: str,
        tur: str,
        sure_dk: int,
        yonetmen: str,
        yas_siniri: str = "Genel İzleyici",
        aciklama: str = "",
        film_id: Optional[int] = None,
    ) -> None:
        self.film_id = film_id
        self.ad = ad
        self.tur = tur
        self.sure_dk = sure_dk
        self.yonetmen = yonetmen
        self.yas_siniri = yas_siniri
        self.aciklama = aciklama

    @property
    def film_id(self) -> Optional[int]:
        return self._film_id

    @film_id.setter
    def film_id(self, deger: Optional[int]) -> None:
        if deger is not None:
            _pozitif_tam_sayi(deger, "Film ID")
        self._film_id = deger

    @property
    def ad(self) -> str:
        return self._ad

    @ad.setter
    def ad(self, deger: str) -> None:
        self._ad = _zorunlu_metin(deger, "Film adı")

    @property
    def tur(self) -> str:
        return self._tur

    @tur.setter
    def tur(self, deger: str) -> None:
        self._tur = _zorunlu_metin(deger, "Film türü")

    @property
    def sure_dk(self) -> int:
        return self._sure_dk

    @sure_dk.setter
    def sure_dk(self, deger: int) -> None:
        self._sure_dk = _pozitif_tam_sayi(deger, "Film süresi (dk)")

    @property
    def yonetmen(self) -> str:
        return self._yonetmen

    @yonetmen.setter
    def yonetmen(self, deger: str) -> None:
        self._yonetmen = _zorunlu_metin(deger, "Yönetmen")

    @property
    def yas_siniri(self) -> str:
        return self._yas_siniri

    @yas_siniri.setter
    def yas_siniri(self, deger: str) -> None:
        self._yas_siniri = _zorunlu_metin(deger, "Yaş sınırı")

    @property
    def aciklama(self) -> str:
        return self._aciklama

    @aciklama.setter
    def aciklama(self, deger: Optional[str]) -> None:
        self._aciklama = "" if deger is None else str(deger).strip()

    def __str__(self) -> str:
        return f"{self.ad} ({self.tur}, {self.sure_dk} dk)"


class Salon:
    """Sinema salonunu temsil eden model sınıfı."""

    GECERLI_TIPLER = ("2D", "3D", "IMAX", "VIP")

    def __init__(
        self,
        ad: str,
        kapasite: int,
        salon_tipi: str,
        salon_id: Optional[int] = None,
    ) -> None:
        self.salon_id = salon_id
        self.ad = ad
        self.kapasite = kapasite
        self.salon_tipi = salon_tipi

    @property
    def salon_id(self) -> Optional[int]:
        return self._salon_id

    @salon_id.setter
    def salon_id(self, deger: Optional[int]) -> None:
        if deger is not None:
            _pozitif_tam_sayi(deger, "Salon ID")
        self._salon_id = deger

    @property
    def ad(self) -> str:
        return self._ad

    @ad.setter
    def ad(self, deger: str) -> None:
        self._ad = _zorunlu_metin(deger, "Salon adı")

    @property
    def kapasite(self) -> int:
        return self._kapasite

    @kapasite.setter
    def kapasite(self, deger: int) -> None:
        self._kapasite = _pozitif_tam_sayi(deger, "Salon kapasitesi")

    @property
    def salon_tipi(self) -> str:
        return self._salon_tipi

    @salon_tipi.setter
    def salon_tipi(self, deger: str) -> None:
        temiz = _zorunlu_metin(deger, "Salon tipi")
        if temiz not in self.GECERLI_TIPLER:
            gecerliler = ", ".join(self.GECERLI_TIPLER)
            raise ValueError(f"Salon tipi şu değerlerden biri olmalıdır: {gecerliler}.")
        self._salon_tipi = temiz

    def __str__(self) -> str:
        return f"{self.ad} ({self.salon_tipi}, {self.kapasite} koltuk)"


class Seans:
    """Bir filmin belirli bir salon ve tarih/saatteki gösterimini temsil eder."""

    def __init__(
        self,
        film_id: int,
        salon_id: int,
        tarih_saat: Union[datetime, str],
        temel_fiyat: SayiTipi,
        seans_id: Optional[int] = None,
        film_adi: Optional[str] = None,
        salon_adi: Optional[str] = None,
        salon_kapasitesi: Optional[int] = None,
    ) -> None:
        self.seans_id = seans_id
        self.film_id = film_id
        self.salon_id = salon_id
        self.tarih_saat = tarih_saat
        self.temel_fiyat = temel_fiyat
        self.film_adi = film_adi
        self.salon_adi = salon_adi
        self.salon_kapasitesi = salon_kapasitesi

    @property
    def seans_id(self) -> Optional[int]:
        return self._seans_id

    @seans_id.setter
    def seans_id(self, deger: Optional[int]) -> None:
        if deger is not None:
            _pozitif_tam_sayi(deger, "Seans ID")
        self._seans_id = deger

    @property
    def film_id(self) -> int:
        return self._film_id

    @film_id.setter
    def film_id(self, deger: int) -> None:
        self._film_id = _pozitif_tam_sayi(deger, "Film ID")

    @property
    def salon_id(self) -> int:
        return self._salon_id

    @salon_id.setter
    def salon_id(self, deger: int) -> None:
        self._salon_id = _pozitif_tam_sayi(deger, "Salon ID")

    @property
    def tarih_saat(self) -> datetime:
        return self._tarih_saat

    @tarih_saat.setter
    def tarih_saat(self, deger: Union[datetime, str]) -> None:
        self._tarih_saat = _tarih_saat_cevir(deger, "Seans tarih/saati")

    @property
    def temel_fiyat(self) -> float:
        return self._temel_fiyat

    @temel_fiyat.setter
    def temel_fiyat(self, deger: SayiTipi) -> None:
        self._temel_fiyat = _sayiya_cevir(deger, "Temel fiyat", sifir_izinli=False)

    def __str__(self) -> str:
        film_etiket = self.film_adi or f"Film #{self.film_id}"
        salon_etiket = self.salon_adi or f"Salon #{self.salon_id}"
        tarih_etiket = self.tarih_saat.strftime("%d.%m.%Y %H:%M")
        return f"{film_etiket} | {salon_etiket} | {tarih_etiket} ({self.temel_fiyat:.2f} TL)"


class Bilet:
    """Ebeveyn bilet sınıfı (varsayılan Tam bilet)."""

    BILET_TURU = "Tam"

    def __init__(
        self,
        seans_id: int,
        musteri_adi: str,
        koltuk_no: str,
        temel_fiyat: SayiTipi,
        bilet_id: Optional[int] = None,
        satis_zamani: Optional[Union[datetime, str]] = None,
        film_adi: Optional[str] = None,
        salon_adi: Optional[str] = None,
        tarih_saat: Optional[Union[datetime, str]] = None,
        kayitli_fiyat: Optional[SayiTipi] = None,
    ) -> None:
        self.bilet_id = bilet_id
        self.seans_id = seans_id
        self.musteri_adi = musteri_adi
        self.koltuk_no = koltuk_no
        self.temel_fiyat = temel_fiyat
        self.satis_zamani = (
            _tarih_saat_cevir(satis_zamani, "Satış zamanı")
            if satis_zamani is not None
            else None
        )
        self.film_adi = film_adi
        self.salon_adi = salon_adi
        self.tarih_saat = (
            _tarih_saat_cevir(tarih_saat, "Seans tarih/saati")
            if tarih_saat is not None
            else None
        )
        self.kayitli_fiyat = (
            _sayiya_cevir(kayitli_fiyat, "Kayıtlı fiyat", sifir_izinli=True)
            if kayitli_fiyat is not None
            else None
        )

    @property
    def bilet_id(self) -> Optional[int]:
        return self._bilet_id

    @bilet_id.setter
    def bilet_id(self, deger: Optional[int]) -> None:
        if deger is not None:
            _pozitif_tam_sayi(deger, "Bilet ID")
        self._bilet_id = deger

    @property
    def seans_id(self) -> int:
        return self._seans_id

    @seans_id.setter
    def seans_id(self, deger: int) -> None:
        self._seans_id = _pozitif_tam_sayi(deger, "Seans ID")

    @property
    def musteri_adi(self) -> str:
        return self._musteri_adi

    @musteri_adi.setter
    def musteri_adi(self, deger: str) -> None:
        self._musteri_adi = _zorunlu_metin(deger, "Müşteri adı")

    @property
    def koltuk_no(self) -> str:
        return self._koltuk_no

    @koltuk_no.setter
    def koltuk_no(self, deger: str) -> None:
        self._koltuk_no = _zorunlu_metin(deger, "Koltuk numarası").upper()

    @property
    def temel_fiyat(self) -> float:
        return self._temel_fiyat

    @temel_fiyat.setter
    def temel_fiyat(self, deger: SayiTipi) -> None:
        self._temel_fiyat = _sayiya_cevir(deger, "Temel fiyat", sifir_izinli=True)

    @property
    def bilet_turu(self) -> str:
        return self.BILET_TURU

    def fiyat_hesapla(self) -> float:
        """Tam bilet için temel fiyatı döndürür (1.0x)."""
        return round(self.temel_fiyat, 2)

    def __str__(self) -> str:
        fiyat = self.kayitli_fiyat if self.kayitli_fiyat is not None else self.fiyat_hesapla()
        return f"[{self.bilet_turu}] {self.musteri_adi} - Koltuk {self.koltuk_no} ({fiyat:.2f} TL)"


class OgrenciBileti(Bilet):
    """Bilet sınıfından türeyen %25 indirimli öğrenci bileti."""

    BILET_TURU = "Ogrenci"
    INDIRIM_ORANI = 0.25

    def __init__(
        self,
        seans_id: int,
        musteri_adi: str,
        koltuk_no: str,
        temel_fiyat: SayiTipi,
        bilet_id: Optional[int] = None,
        satis_zamani: Optional[Union[datetime, str]] = None,
        film_adi: Optional[str] = None,
        salon_adi: Optional[str] = None,
        tarih_saat: Optional[Union[datetime, str]] = None,
        kayitli_fiyat: Optional[SayiTipi] = None,
    ) -> None:
        super().__init__(
            seans_id=seans_id,
            musteri_adi=musteri_adi,
            koltuk_no=koltuk_no,
            temel_fiyat=temel_fiyat,
            bilet_id=bilet_id,
            satis_zamani=satis_zamani,
            film_adi=film_adi,
            salon_adi=salon_adi,
            tarih_saat=tarih_saat,
            kayitli_fiyat=kayitli_fiyat,
        )

    def fiyat_hesapla(self) -> float:
        """Öğrenci bileti için %25 indirimli fiyat hesaplar (0.75x)."""
        return round(self.temel_fiyat * (1.0 - self.INDIRIM_ORANI), 2)


class VipBileti(Bilet):
    """Bilet sınıfından türeyen %50 ek ücretli VIP bilet."""

    BILET_TURU = "VIP"
    EK_UCRET_ORANI = 0.50

    def __init__(
        self,
        seans_id: int,
        musteri_adi: str,
        koltuk_no: str,
        temel_fiyat: SayiTipi,
        bilet_id: Optional[int] = None,
        satis_zamani: Optional[Union[datetime, str]] = None,
        film_adi: Optional[str] = None,
        salon_adi: Optional[str] = None,
        tarih_saat: Optional[Union[datetime, str]] = None,
        kayitli_fiyat: Optional[SayiTipi] = None,
    ) -> None:
        super().__init__(
            seans_id=seans_id,
            musteri_adi=musteri_adi,
            koltuk_no=koltuk_no,
            temel_fiyat=temel_fiyat,
            bilet_id=bilet_id,
            satis_zamani=satis_zamani,
            film_adi=film_adi,
            salon_adi=salon_adi,
            tarih_saat=tarih_saat,
            kayitli_fiyat=kayitli_fiyat,
        )

    def fiyat_hesapla(self) -> float:
        """VIP bilet için %50 ek ücretli fiyat hesaplar (1.50x)."""
        return round(self.temel_fiyat * (1.0 + self.EK_UCRET_ORANI), 2)


def bilet_olustur(
    bilet_turu: str,
    seans_id: int,
    musteri_adi: str,
    koltuk_no: str,
    temel_fiyat: SayiTipi,
    bilet_id: Optional[int] = None,
    satis_zamani: Optional[Union[datetime, str]] = None,
    film_adi: Optional[str] = None,
    salon_adi: Optional[str] = None,
    tarih_saat: Optional[Union[datetime, str]] = None,
    kayitli_fiyat: Optional[SayiTipi] = None,
) -> Bilet:
    """Seçilen bilet türüne göre uygun Bilet alt sınıfından nesne üretir."""
    sinif_haritasi = {
        "Tam": Bilet,
        "Ogrenci": OgrenciBileti,
        "VIP": VipBileti,
    }
    temiz_tur = _zorunlu_metin(bilet_turu, "Bilet türü")
    sinif = sinif_haritasi.get(temiz_tur)
    if sinif is None:
        gecerliler = ", ".join(GECERLI_BILET_TURLERI)
        raise ValueError(f"Geçersiz bilet türü: '{temiz_tur}'. Geçerli türler: {gecerliler}.")
    return sinif(
        seans_id=seans_id,
        musteri_adi=musteri_adi,
        koltuk_no=koltuk_no,
        temel_fiyat=temel_fiyat,
        bilet_id=bilet_id,
        satis_zamani=satis_zamani,
        film_adi=film_adi,
        salon_adi=salon_adi,
        tarih_saat=tarih_saat,
        kayitli_fiyat=kayitli_fiyat,
    )
