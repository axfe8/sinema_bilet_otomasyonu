# =============================================================================
# kod/veritabani.py
# =============================================================================
# AMAÇ:
#   PostgreSQL bağlantısını yöneten ve uygulamadaki tüm SQL CRUD işlemlerini
#   tek bir yerde toplayan VeriTabani erişim sınıfını içerir.
#
# KARŞILANAN PROJE KISITLARI:
#   - Tüm SQL işlemlerini toplayan ayrı bir veri tabanı erişim sınıfı (VeriTabani).
#   - Bağlantı, kısıt ihlali (ForeignKeyViolation, UniqueViolation) ve sorgu
#     hatalarında try/except + rollback ile güvenli hata yönetimi.
# =============================================================================

import os
from pathlib import Path
from typing import Dict, List, Optional, Set, Union

import psycopg2
from psycopg2 import errors as pg_errors
from dotenv import load_dotenv

from modeller import Bilet, Film, Salon, Seans, bilet_olustur


def _env_yukle() -> None:
    """Önce kod/.env, yoksa proje kökündeki .env dosyasını yükler."""
    kod_dizini = Path(__file__).resolve().parent
    adaylar = [kod_dizini / ".env", kod_dizini.parent / ".env"]
    for yol in adaylar:
        if yol.exists():
            load_dotenv(dotenv_path=yol, override=False)
            return
    load_dotenv(override=False)


class VeriTabani:
    """PostgreSQL bağlantısını ve tüm SQL CRUD işlemlerini yöneten sınıf."""

    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[str] = None,
        dbname: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
    ) -> None:
        _env_yukle()
        self._host = host or os.getenv("DB_HOST", "localhost")
        self._port = str(port or os.getenv("DB_PORT", "5432"))
        self._dbname = dbname or os.getenv("DB_NAME", "sinema_bilet")
        self._user = user or os.getenv("DB_USER", "postgres")
        self._password = password if password is not None else os.getenv("DB_PASSWORD", "")
        self._baglanti = None

    @property
    def baglanti_bilgisi(self) -> str:
        return f"{self._user}@{self._host}:{self._port}/{self._dbname}"

    def baglanti_ac(self) -> None:
        """PostgreSQL veritabanına bağlantı açar."""
        if self._baglanti is not None and self._baglanti.closed == 0:
            return
        try:
            self._baglanti = psycopg2.connect(
                host=self._host,
                port=self._port,
                dbname=self._dbname,
                user=self._user,
                password=self._password,
            )
            self._baglanti.autocommit = True
        except psycopg2.OperationalError as exc:
            raise ConnectionError(
                f"PostgreSQL veritabanına bağlanılamadı ({self.baglanti_bilgisi}). "
                f"Servisin çalıştığını ve .env bilgilerini kontrol edin.\nDetay: {exc}"
            ) from exc

    def baglanti_kapat(self) -> None:
        """Açık PostgreSQL bağlantısını güvenli şekilde kapatır."""
        if self._baglanti is not None and self._baglanti.closed == 0:
            self._baglanti.close()
        self._baglanti = None

    def baglanti_test_et(self) -> bool:
        """Bağlantının aktif olduğunu SELECT 1 sorgusu ile doğrular."""
        self.baglanti_ac()
        with self._baglanti.cursor() as imlec:
            imlec.execute("SELECT 1;")
            return imlec.fetchone() is not None

    def _baglanti_hazirla(self):
        if self._baglanti is None or self._baglanti.closed != 0:
            self.baglanti_ac()
        return self._baglanti

    def _hata_isle(self, exc: Exception, islem: str) -> None:
        """Hata durumunda rollback yapar ve Türkçe hata mesajı fırlatır."""
        if (
            self._baglanti is not None
            and self._baglanti.closed == 0
            and not self._baglanti.autocommit
        ):
            self._baglanti.rollback()

        if isinstance(exc, pg_errors.UniqueViolation):
            kist = getattr(exc.diag, "constraint_name", "") or ""
            if kist == "uq_seans_koltuk":
                raise ValueError("Seçilen koltuk bu seans için zaten satılmış.") from exc
            if kist == "uq_salon_tarih_saat":
                raise ValueError("Bu salonda seçilen tarih ve saatte zaten bir seans mevcut.") from exc
            if "salonlar" in kist:
                raise ValueError("Bu isimde bir salon zaten kayıtlı.") from exc
            raise ValueError(f"{islem} sırasında benzersizlik (UNIQUE) kısıtı ihlal edildi.") from exc

        if isinstance(exc, (pg_errors.ForeignKeyViolation, pg_errors.RestrictViolation)):
            raise ValueError(
                f"{islem} yapılamadı: Bu kayıt başka tablolar tarafından kullanılıyor "
                "(ör. aktif seansı olan film/salon veya satılmış bileti olan seans silinemez)."
            ) from exc

        if isinstance(exc, pg_errors.CheckViolation):
            raise ValueError(f"{islem} sırasında veri kısıtı (CHECK) ihlal edildi.") from exc

        if isinstance(exc, pg_errors.NotNullViolation):
            raise ValueError(f"{islem} sırasında zorunlu bir alan boş bırakıldı.") from exc

        raise RuntimeError(f"{islem} sırasında veritabanı hatası oluştu: {exc}") from exc

    # =========================================================================
    # FİLM CRUD İŞLEMLERİ
    # =========================================================================

    def filmleri_listele(self, arama_metni: Optional[str] = None) -> List[Film]:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                if arama_metni and arama_metni.strip():
                    desen = f"%{arama_metni.strip()}%"
                    imlec.execute(
                        """
                        SELECT film_id, ad, tur, sure_dk, yonetmen, yas_siniri, aciklama
                        FROM filmler
                        WHERE ad ILIKE %s OR tur ILIKE %s OR yonetmen ILIKE %s
                        ORDER BY film_id;
                        """,
                        (desen, desen, desen),
                    )
                else:
                    imlec.execute(
                        """
                        SELECT film_id, ad, tur, sure_dk, yonetmen, yas_siniri, aciklama
                        FROM filmler
                        ORDER BY film_id;
                        """
                    )
                satirlar = imlec.fetchall()
            return [
                Film(
                    film_id=s[0],
                    ad=s[1],
                    tur=s[2],
                    sure_dk=s[3],
                    yonetmen=s[4],
                    yas_siniri=s[5],
                    aciklama=s[6] or "",
                )
                for s in satirlar
            ]
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Film listeleme")
            return []

    def film_ekle(self, film: Film) -> int:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    """
                    INSERT INTO filmler (ad, tur, sure_dk, yonetmen, yas_siniri, aciklama)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING film_id;
                    """,
                    (
                        film.ad,
                        film.tur,
                        film.sure_dk,
                        film.yonetmen,
                        film.yas_siniri,
                        film.aciklama,
                    ),
                )
                yeni_id = imlec.fetchone()[0]
            conn.commit()
            film.film_id = yeni_id
            return yeni_id
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Film ekleme")
            return -1

    def film_guncelle(self, film: Film) -> None:
        if film.film_id is None:
            raise ValueError("Güncellenecek filmin ID bilgisi eksik.")
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    """
                    UPDATE filmler
                    SET ad = %s, tur = %s, sure_dk = %s, yonetmen = %s,
                        yas_siniri = %s, aciklama = %s
                    WHERE film_id = %s;
                    """,
                    (
                        film.ad,
                        film.tur,
                        film.sure_dk,
                        film.yonetmen,
                        film.yas_siniri,
                        film.aciklama,
                        film.film_id,
                    ),
                )
                if imlec.rowcount == 0:
                    raise ValueError(f"ID={film.film_id} olan film bulunamadı.")
            conn.commit()
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Film güncelleme")

    def film_sil(self, film_id: int) -> None:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute("DELETE FROM filmler WHERE film_id = %s;", (film_id,))
                if imlec.rowcount == 0:
                    raise ValueError(f"ID={film_id} olan film bulunamadı.")
            conn.commit()
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Film silme")

    # =========================================================================
    # SALON CRUD İŞLEMLERİ
    # =========================================================================

    def salonlari_listele(self) -> List[Salon]:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    """
                    SELECT salon_id, ad, kapasite, salon_tipi
                    FROM salonlar
                    ORDER BY salon_id;
                    """
                )
                satirlar = imlec.fetchall()
            return [
                Salon(salon_id=s[0], ad=s[1], kapasite=s[2], salon_tipi=s[3])
                for s in satirlar
            ]
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Salon listeleme")
            return []

    def salon_ekle(self, salon: Salon) -> int:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    """
                    INSERT INTO salonlar (ad, kapasite, salon_tipi)
                    VALUES (%s, %s, %s)
                    RETURNING salon_id;
                    """,
                    (salon.ad, salon.kapasite, salon.salon_tipi),
                )
                yeni_id = imlec.fetchone()[0]
            conn.commit()
            salon.salon_id = yeni_id
            return yeni_id
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Salon ekleme")
            return -1

    def salon_guncelle(self, salon: Salon) -> None:
        if salon.salon_id is None:
            raise ValueError("Güncellenecek salonun ID bilgisi eksik.")
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    """
                    UPDATE salonlar
                    SET ad = %s, kapasite = %s, salon_tipi = %s
                    WHERE salon_id = %s;
                    """,
                    (salon.ad, salon.kapasite, salon.salon_tipi, salon.salon_id),
                )
                if imlec.rowcount == 0:
                    raise ValueError(f"ID={salon.salon_id} olan salon bulunamadı.")
            conn.commit()
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Salon güncelleme")

    def salon_sil(self, salon_id: int) -> None:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute("DELETE FROM salonlar WHERE salon_id = %s;", (salon_id,))
                if imlec.rowcount == 0:
                    raise ValueError(f"ID={salon_id} olan salon bulunamadı.")
            conn.commit()
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Salon silme")

    # =========================================================================
    # SEANS CRUD İŞLEMLERİ
    # =========================================================================

    def seanslari_listele(self) -> List[Seans]:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    """
                    SELECT s.seans_id, s.film_id, f.ad AS film_adi,
                           s.salon_id, sl.ad AS salon_adi, sl.kapasite,
                           s.tarih_saat, s.temel_fiyat
                    FROM seanslar s
                    JOIN filmler f ON s.film_id = f.film_id
                    JOIN salonlar sl ON s.salon_id = sl.salon_id
                    ORDER BY s.tarih_saat;
                    """
                )
                satirlar = imlec.fetchall()
            return [
                Seans(
                    seans_id=s[0],
                    film_id=s[1],
                    film_adi=s[2],
                    salon_id=s[3],
                    salon_adi=s[4],
                    salon_kapasitesi=s[5],
                    tarih_saat=s[6],
                    temel_fiyat=s[7],
                )
                for s in satirlar
            ]
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Seans listeleme")
            return []

    def seans_ekle(self, seans: Seans) -> int:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    """
                    INSERT INTO seanslar (film_id, salon_id, tarih_saat, temel_fiyat)
                    VALUES (%s, %s, %s, %s)
                    RETURNING seans_id;
                    """,
                    (seans.film_id, seans.salon_id, seans.tarih_saat, seans.temel_fiyat),
                )
                yeni_id = imlec.fetchone()[0]
            conn.commit()
            seans.seans_id = yeni_id
            return yeni_id
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Seans ekleme")
            return -1

    def seans_guncelle(self, seans: Seans) -> None:
        if seans.seans_id is None:
            raise ValueError("Güncellenecek seansın ID bilgisi eksik.")
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    """
                    UPDATE seanslar
                    SET film_id = %s, salon_id = %s, tarih_saat = %s, temel_fiyat = %s
                    WHERE seans_id = %s;
                    """,
                    (
                        seans.film_id,
                        seans.salon_id,
                        seans.tarih_saat,
                        seans.temel_fiyat,
                        seans.seans_id,
                    ),
                )
                if imlec.rowcount == 0:
                    raise ValueError(f"ID={seans.seans_id} olan seans bulunamadı.")
            conn.commit()
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Seans güncelleme")

    def seans_sil(self, seans_id: int) -> None:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute("DELETE FROM seanslar WHERE seans_id = %s;", (seans_id,))
                if imlec.rowcount == 0:
                    raise ValueError(f"ID={seans_id} olan seans bulunamadı.")
            conn.commit()
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Seans silme")

    # =========================================================================
    # BİLET CRUD İŞLEMLERİ
    # =========================================================================

    def dolu_koltuklari_getir(self, seans_id: int) -> Set[str]:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    "SELECT koltuk_no FROM biletler WHERE seans_id = %s;",
                    (seans_id,),
                )
                return {s[0].upper() for s in imlec.fetchall()}
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Dolu koltuk sorgulama")
            return set()

    def biletleri_listele(self, filtre: Optional[str] = None) -> List[Bilet]:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                temel_sorgu = """
                    SELECT b.bilet_id, b.seans_id, f.ad AS film_adi, sl.ad AS salon_adi,
                           s.tarih_saat, s.temel_fiyat, b.musteri_adi, b.koltuk_no,
                           b.bilet_turu, b.fiyat, b.satis_zamani
                    FROM biletler b
                    JOIN seanslar s ON b.seans_id = s.seans_id
                    JOIN filmler f ON s.film_id = f.film_id
                    JOIN salonlar sl ON s.salon_id = sl.salon_id
                """
                if filtre and filtre.strip():
                    desen = f"%{filtre.strip()}%"
                    imlec.execute(
                        temel_sorgu
                        + """
                        WHERE b.musteri_adi ILIKE %s
                           OR f.ad ILIKE %s
                           OR b.koltuk_no ILIKE %s
                        ORDER BY b.satis_zamani DESC, b.bilet_id DESC;
                        """,
                        (desen, desen, desen),
                    )
                else:
                    imlec.execute(
                        temel_sorgu + " ORDER BY b.satis_zamani DESC, b.bilet_id DESC;"
                    )
                satirlar = imlec.fetchall()
            return [
                bilet_olustur(
                    bilet_turu=s[8],
                    bilet_id=s[0],
                    seans_id=s[1],
                    film_adi=s[2],
                    salon_adi=s[3],
                    tarih_saat=s[4],
                    temel_fiyat=s[5],
                    musteri_adi=s[6],
                    koltuk_no=s[7],
                    kayitli_fiyat=s[9],
                    satis_zamani=s[10],
                )
                for s in satirlar
            ]
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Bilet listeleme")
            return []

    def bilet_ekle(self, bilet: Bilet) -> int:
        conn = self._baglanti_hazirla()
        hesaplanan_fiyat = bilet.fiyat_hesapla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    """
                    INSERT INTO biletler (seans_id, musteri_adi, koltuk_no, bilet_turu, fiyat)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING bilet_id, satis_zamani;
                    """,
                    (
                        bilet.seans_id,
                        bilet.musteri_adi,
                        bilet.koltuk_no,
                        bilet.bilet_turu,
                        hesaplanan_fiyat,
                    ),
                )
                yeni_id, satis_zamani = imlec.fetchone()
            conn.commit()
            bilet.bilet_id = yeni_id
            bilet.satis_zamani = satis_zamani
            bilet.kayitli_fiyat = hesaplanan_fiyat
            return yeni_id
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Bilet satışı")
            return -1

    def bilet_guncelle(self, bilet: Bilet) -> None:
        if bilet.bilet_id is None:
            raise ValueError("Güncellenecek biletin ID bilgisi eksik.")
        conn = self._baglanti_hazirla()
        hesaplanan_fiyat = bilet.fiyat_hesapla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    """
                    UPDATE biletler
                    SET musteri_adi = %s, koltuk_no = %s, bilet_turu = %s, fiyat = %s
                    WHERE bilet_id = %s;
                    """,
                    (
                        bilet.musteri_adi,
                        bilet.koltuk_no,
                        bilet.bilet_turu,
                        hesaplanan_fiyat,
                        bilet.bilet_id,
                    ),
                )
                if imlec.rowcount == 0:
                    raise ValueError(f"ID={bilet.bilet_id} olan bilet bulunamadı.")
            conn.commit()
            bilet.kayitli_fiyat = hesaplanan_fiyat
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Bilet güncelleme")

    def bilet_sil(self, bilet_id: int) -> None:
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute("DELETE FROM biletler WHERE bilet_id = %s;", (bilet_id,))
                if imlec.rowcount == 0:
                    raise ValueError(f"ID={bilet_id} olan bilet bulunamadı.")
            conn.commit()
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Bilet iptali")

    def satis_ozeti_getir(self) -> Dict[str, Union[int, float]]:
        """Toplam satılan bilet sayısını ve toplam hasılatı döndürür."""
        conn = self._baglanti_hazirla()
        try:
            with conn.cursor() as imlec:
                imlec.execute(
                    "SELECT COUNT(*), COALESCE(SUM(fiyat), 0) FROM biletler;"
                )
                adet, toplam = imlec.fetchone()
            return {
                "toplam_bilet": int(adet),
                "toplam_hasilat": round(float(toplam), 2),
            }
        except psycopg2.Error as exc:
            self._hata_isle(exc, "Satış özeti sorgulama")
            return {"toplam_bilet": 0, "toplam_hasilat": 0.0}
