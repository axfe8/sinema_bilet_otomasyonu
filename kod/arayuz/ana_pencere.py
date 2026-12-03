# =============================================================================
# kod/arayuz/ana_pencere.py
# =============================================================================
# AMAÇ:
#   Uygulamanın ana penceresini (QMainWindow) ve 4 farklı ekranı barındıran
#   sekme yapısını (QTabWidget) yönetir.
#
# KARŞILANAN PROJE KISITLARI:
#   - En az 3 pencere/sekme gereksinimini 4 sekme ile karşılar.
#
# İŞLEYİŞ:
#   1. VeriTabani nesnesini parametre olarak alır ve tüm sekmelere aktarır.
#   2. QTabWidget içinde şu 4 sekmeyi oluşturur:
#      - Film Yönetimi (FilmSekmesi)
#      - Salon ve Seans Yönetimi (SalonSeansSekmesi)
#      - Bilet Satış (BiletSatisSekmesi)
#      - Satılan Biletler (BiletListesiSekmesi)
#   3. Sekmeler arası geçişte (currentChanged sinyali) ilgili sekmenin
#      verilerini güncelleyerek tüm ekranların senkronize kalmasını sağlar
#      (ör. yeni eklenen film veya seans diğer sekmelerde anında görünür).
#   4. Durum çubuğunda (QStatusBar) veritabanı bağlantı durumunu ve son
#      işlem bilgisini gösterir.
# =============================================================================
