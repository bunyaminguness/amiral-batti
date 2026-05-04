# Amiral Battı - Proje Raporu Taslağı

## 1. Proje Tanımı

- Projenin amacı ve kapsamı
- Amiral Battı oyununun genel açıklaması
- İki oyunculu, ağ tabanlı mimari seçiminin gerekçesi
- Dersin öğrenme çıktılarıyla ilişkisi

## 2. Kullanılan Teknolojiler

- Python 3.10+ (programlama dili)
- PyQt5 (grafik kullanıcı arayüzü)
- socket modülü (TCP ağ iletişimi)
- threading modülü (çoklu iş parçacığı yönetimi)
- JSON (mesaj serileştirme formatı)
- argparse (komut satırı argüman işleme)

## 3. Sistem Mimarisi

- İstemci-Sunucu (Client-Server) modeli
- Sunucunun merkezi otorite rolü
- İstemcilerin sunucu üzerinden dolaylı iletişimi
- Thread yapısı ve eşzamanlılık yönetimi
- Bağlantı yönetimi ve oda (room) sistemi
- Mimari diyagramı

## 4. Sunucu-İstemci Haberleşmesi

- TCP socket kullanımı
- Bağlantı kurulumu (3-way handshake)
- Veri akışı ve tamponlama stratejisi
- Mesaj sınırlandırma (newline delimiter)
- Thread-güvenli iletişim
- Hata yönetimi ve bağlantı kopması senaryoları
- Akış diyagramı

## 5. JSON Mesaj Protokolü

- Mesaj formatı ve yapısı
- Mesaj tipleri:
  - CLIENT_HELLO
  - PLAYER_ASSIGNED
  - OPPONENT_JOINED
  - PLACE_SHIPS
  - PLAYER_READY
  - GAME_START
  - ATTACK
  - ATTACK_RESULT
  - GAME_OVER
  - OPPONENT_DISCONNECTED
  - PLAY_AGAIN_REQUEST
  - RESET_GAME
- Örnek mesaj akışları
- Protokol tasarım kararları

## 6. Oyun Kuralları

- 10x10 oyun tahtası
- Gemi tipleri ve sayıları (Amiral, Kruvazör, Muhrip, Denizaltı)
- Yerleştirme kuralları
- Sıra tabanlı atış mekanizması
- İsabet, ıska ve batırma mantığı
- Oyun bitiş koşulları
- Tekrar oynama mekanizması

## 7. Arayüz Tasarımı

- Başlangıç ekranı (bağlantı formu)
- Gemi yerleştirme ekranı
  - Grid arayüzü
  - Gemi listesi ve yön kontrolü
  - Rastgele yerleştirme
  - Önizleme (hover efekti)
- Oyun ekranı
  - İkili tahta görünümü (benim alanım / rakip alanı)
  - Sıra göstergesi
  - Oyun logu
- Bitiş ekranı
- Renk kodlaması ve görsel tasarım
- Ekran görüntüleri

## 8. Test Senaryoları

| Senaryo | Açıklama | Beklenen Sonuç |
|---------|----------|----------------|
| Aynı bilgisayarda test | İki istemci localhost'ta | Oyun normal çalışır |
| Farklı bilgisayardan test | LAN üzerinden bağlantı | Oyun normal çalışır |
| Sunucu kapanması | Sunucu beklenmedik kapanır | İstemciler uyarı alır |
| İstemci kopması | Bir oyuncu bağlantısı kopar | Diğer oyuncu bilgilendirilir |
| Geçersiz atış | Aynı kareye tekrar atış | Hata mesajı gösterilir |
| Sıra dışı hamle | Sıra yokken atış denemesi | Atış engellenir |
| Tekrar oynama | Oyun bitince tekrar oyna | Yeni oyun başlar |
| Gemi yerleştirme hatası | Üst üste gemi koyma | Yerleştirme reddedilir |

## 9. Karşılaşılan Sorunlar

- TCP stream'de mesaj sınırlandırma problemi ve çözümü
- Qt UI thread güvenliği ve sinyal-slot mekanizması
- Cross-platform uyumluluk (Windows/Mac/Linux)
- Bağlantı kopması tespiti ve yönetimi
- Eşzamanlı gemi yerleştirme senkronizasyonu

## 10. Sonuç

- Projenin başarıyla tamamlanması
- Öğrenilen kavramlar:
  - Socket programlama
  - TCP/IP protokolü
  - İstemci-sunucu mimarisi
  - Çoklu iş parçacığı (multithreading)
  - JSON veri serileştirme
  - GUI programlama
- Gelecek geliştirme önerileri:
  - Çoklu oda desteği
  - Sohbet özelliği
  - Skor tablosu
  - Animasyonlar ve ses efektleri
