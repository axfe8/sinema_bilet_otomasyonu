# Sinema Bilet Otomasyonu

## Proje Amacı
Sinema salonlarındaki film, salon, seans ve bilet satış süreçlerini grafiksel kullanıcı arayüzü (GUI) ve ilişkisel veritabanı üzerinden yöneten masaüstü otomasyon uygulamasıdır.

### Temel Özellikler
- **Film Yönetimi:** Film ekleme, listeleme, güncelleme, silme ve ad/tür/yönetmene göre anlık arama.
- **Salon ve Seans Yönetimi:** 2D / 3D / IMAX / VIP salon tanımlama (en fazla 260 koltuk, `A1`–`Z10`) ve çakışma kontrollü seans planlama.
- **Bilet Satışı ve Görsel Koltuk Seçimi:** Seans bazlı canlı doluluk durumu, boş/dolu/seçili renkli koltuk ızgarası ve `Bilet` / `OgrenciBileti` (%25 indirim) / `VipBileti` (%50 ek ücret) kalıtım yapısıyla otomatik fiyat hesaplama.
- **Satılan Biletler ve Hasılat Özeti:** Satılan biletleri listeleme, filtreleme, müşteri/koltuk/bilet türü güncelleme, bilet iptali ve toplam bilet/hasılat özeti.
- **Hata Yönetimi:** Model katmanında `@property` doğrulaması, PostgreSQL'de `FOREIGN KEY` / `UNIQUE` / `CHECK` / `RESTRICT` kısıtları ve arayüzde `try/except` ile Türkçe uyarı pencereleri.

## Grup Üyeleri ve Görev Dağılımı
| Üye Adı Soyadı | Görev Dağılımı |
|---|---|
| Ege Baran ŞEN | Proje mimarisi ve klasör yapısı, PostgreSQL veritabanı şeması (`veritabani.sql`), OOP model sınıfları (`kod/modeller.py`), `VeriTabani` erişim katmanı (`kod/veritabani.py`) ve model birim testleri (`kod/test_modeller.py`) |
| Yunus Emre Yıldırım | PyQt6 arayüz tasarımı ve ekranlarının geliştirilmesi (`kod/main.py`, `kod/arayuz/*.py`), sekme senkronizasyonu, görsel koltuk seçimi, arayüz hata yönetimi ve veritabanı entegrasyon testleri (`kod/test_veritabani.py`) |

## Kullanılan Teknolojiler
- **Programlama Dili:** Python 3 (3.11+ önerilir)
- **GUI Modülü:** PyQt6
- **Veri Tabanı:** PostgreSQL (`psycopg2-binary`)
- **Yapılandırma:** `python-dotenv` (`.env`)

## Kurulum ve Çalıştırma Adımları

### 1. Veritabanı Kurulumu
PostgreSQL üzerinde `sinema_bilet` veritabanını oluşturun ve kök dizindeki `veritabani.sql` dosyasını çalıştırın:
```sql
CREATE DATABASE sinema_bilet WITH ENCODING = 'UTF8';
\c sinema_bilet
\i 'veritabani.sql'
```

### 2. Bağımlılıkların Kurulumu
```bash
cd kod
pip install -r requirements.txt
```

### 3. Veritabanı Bağlantı Ayarları
`kod/.env.example` dosyasını `kod/.env` olarak kopyalayıp kendi PostgreSQL kullanıcı adı, port ve şifrenizi girin:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=sinema_bilet
DB_USER=postgres
DB_PASSWORD=sifreniz
```

### 4. Uygulamayı Çalıştırma
```bash
cd kod
python main.py
```

### 5. Testleri Çalıştırma
Model birim testlerini (`test_modeller.py`) ve PostgreSQL entegrasyon testlerini (`test_veritabani.py`) proje kök dizininden çalıştırmak için:
```bash
python -m unittest discover -s kod -p "test_*.py" -v
```

## GitHub Depo Bağlantısı
- https://github.com/axfe8/sinema_bilet_otomasyonu

## Yapay Zekâ Kullanım Beyanı

Arayüz kısmı, veritabanı kısmı ve dokümantasyon kısmında yapay zekadan destek alınmıştır. Arayüzün tasarımı, genel arayüz kurgusu kısmında cluade, veritabanı ve dokümantasyon kısmında gemini'dan destek alınmıştır. Yapay zeka kullanılmadan tüm kurgu oluşturulmuş ve yorum satırı şeklinde hangi dosyaların olacağı ve dosyaların içerisinde hangi mantıkların olacağı kurgulanmıştır. OOP iş mantığı kısmında yapay zekadan destek alınmamıştır. Kodlarda iş mantığını kodlarken back end tarafında çabalanmasına rağmen çözülemeyen kısımlarda iş mantığı için değil kodlama bilgisinin yetmediği yerde doğru yolu bulabilmek için kısıtlı bir alanda yapay zeka kullanılmıştır. Back end dışı olan kısımlardaki kodlarda da yapay zeka kullanılmıştır.