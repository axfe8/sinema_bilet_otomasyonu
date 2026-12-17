# Sinema Bilet Otomasyonu

## Proje Amacı
Sinema salonlarındaki film, salon, seans ve bilet satış süreçlerini grafiksel kullanıcı arayüzü (GUI) ve ilişkisel veritabanı üzerinden yöneten masaüstü otomasyon uygulamasıdır.

## Grup Üyeleri ve Görev Dağılımı
| Üye Adı Soyadı | Görev Dağılımı |
|---|---|
| Ege Baran ŞEN | Proje mimarisi ve klasör yapısı, PostgreSQL veritabanı şeması (`veritabani.sql`), OOP model sınıfları (`kod/modeller.py`), `VeriTabani` erişim katmanı (`kod/veritabani.py`) ve entegrasyon testleri |
| Yunus Emre Yıldırım | PyQt6 arayüz tasarımı ve ekranlarının geliştirilmesi (`kod/main.py`, `kod/arayuz/*.py`), sekme senkronizasyonu, görsel koltuk seçimi ve arayüz hata yönetimi |

## Kullanılan Teknolojiler
- **Programlama Dili:** Python 3
- **GUI Modülü:** PyQt6
- **Veri Tabanı:** PostgreSQL (`psycopg2-binary`)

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
`kod/.env.example` dosyasını `kod/.env` olarak kopyalayıp kendi PostgreSQL kullanıcı adı ve şifrenizi girin:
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

## GitHub Depo Bağlantısı
- https://github.com/axfe8/sinema_bilet_otomasyonu

## Yapay Zekâ Kullanım Beyanı


