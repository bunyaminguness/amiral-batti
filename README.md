# ⚓ Amiral Battı - Bilgisayar Ağları Projesi

İki oyunculu, ağ tabanlı Amiral Battı (Battleship) oyunu. Python, PyQt5 ve TCP socket kullanılarak geliştirilmiştir.

## 📁 Dosya Yapısı

```
amiral_batti/
│
├── server/
│   ├── __init__.py
│   └── server.py          # Sunucu (konsol uygulaması)
│
├── client/
│   ├── __init__.py
│   ├── main.py             # İstemci ana uygulama
│   ├── network.py          # Ağ iletişim modülü
│   ├── game_state.py       # Oyun durumu yönetimi
│   └── ui/
│       ├── __init__.py
│       ├── start_screen.py # Başlangıç ekranı
│       ├── game_screen.py  # Oyun ekranı (yerleştirme + savaş)
│       ├── end_screen.py   # Bitiş ekranı
│       └── widgets.py      # Özel widget'lar (tahta, hücre vs.)
│
├── common/
│   ├── __init__.py
│   ├── protocol.py         # JSON mesaj protokolü
│   └── constants.py        # Oyun sabitleri
│
├── requirements.txt
├── README.md
└── report_outline.md
```

## 🔧 Kurulum

### Gereksinimler
- Python 3.10 veya üstü
- pip (Python paket yöneticisi)

### Bağımlılıkları Yükleme

```bash
cd amiral-batti
pip install -r requirements.txt
```

## 🚀 Çalıştırma

### 1. Sunucuyu Başlat

```bash
python server/server.py
```

Varsayılan ayarlar: `0.0.0.0:5000`

Özel port ile:
```bash
python server/server.py --port 8080
```

Özel host ve port ile:
```bash
python server/server.py --host 0.0.0.0 --port 5000
```

IPv6 dual-stack ile:
```bash
python server/server.py --host :: --port 5050
```

Linux üzerinde bu modda sunucu IPv6 üzerinden dinler ve IPv4 istemciler de aynı porta bağlanabilir. Kontrol etmek için:
```bash
ss -ltnp | grep 5050
```

Beklenen dinleme adresi örneği: `[::]:5050`

### IPv4 Public IP Değişirse IPv6 ile Bağlantı

Ev veya mobil bağlantılarda IPv4 public IP adresi değişebilir. Sunucunun IPv6 adresi sabitse veya daha uzun süre aynı kalıyorsa oyuncular doğrudan IPv6 adresiyle bağlanabilir.

Sunucuyu IPv6 dual-stack modunda başlatın:
```bash
python server/server.py --host :: --port 5050
```

İstemci arayüzünde IPv6 adresini köşeli parantez olmadan girin:
```text
Host: 2a00:1d37:117:5e01:xxxx:xxxx:xxxx:xxxx
Port: 5050
```

Bu modda IPv6 destekli ağlarda oyuncular IPv6 üzerinden, IPv4 istemciler ise IPv4 üzerinden aynı porta bağlanabilir. Sunucu başlangıç loglarında sistemdeki kullanılabilir IPv6 adresleri listelenmez; yalnızca bind edilen host/port ve protokol bilgisi yazılır.

### 2. İstemciyi Başlat

```bash
python client/main.py
```

İstemci arayüzünde:
1. Oyuncu adınızı girin
2. Sunucu IP adresini girin
3. Port numarasını girin
4. "Bağlan" butonuna tıklayın

## 🧪 Test Senaryoları

### Aynı Bilgisayarda Test

1. Bir terminal açın ve sunucuyu başlatın:
   ```bash
   python server/server.py
   ```

2. İki ayrı terminal açın ve her birinde istemci başlatın:
   ```bash
   python client/main.py
   ```

3. Her iki istemcide de:
   - Sunucu IP: `127.0.0.1`
   - Port: `5000`

IPv6 local test için sunucuyu şöyle başlatabilirsiniz:
```bash
python server/server.py --host :: --port 5050
```

İstemci arayüzünde:
- Sunucu IP: `::1`
- Port: `5050`

IPv6 ağ adresiyle bağlanacak istemci örneği:
```text
Host: 2a00:1d37:117:5e01:xxxx:xxxx:xxxx:xxxx
Port: 5050
```

### Farklı Bilgisayarlardan Test

1. Sunucu bilgisayarında:
   ```bash
   python server/server.py --host 0.0.0.0 --port 5000
   ```

   IPv6 dual-stack için:
   ```bash
   python server/server.py --host :: --port 5050
   ```

2. İstemci bilgisayarlarında:
   - Sunucu IP: Sunucu bilgisayarının IP adresi
   - Port: `5000`

3. Aynı ağdayken sunucu IP'sini öğrenmek için:
   - **Mac/Linux:** `ifconfig` veya `hostname -I`
   - **Windows:** `ipconfig`

4. IPv6 ve IPv4 erişimini terminalden test etmek için:
   ```bash
   python server/server.py --host :: --port 5050
   nc -6 -vz IPV6_ADRESI 5050
   nc -vz IPV4_ADRESI 5050
   ```

### AWS Üzerinde Çalıştırma

1. **EC2 Instance** oluşturun (Ubuntu önerilir).

2. **Security Group** ayarlarında TCP port 5000'i açın:
   - Type: Custom TCP
   - Port Range: 5000
   - Source: 0.0.0.0/0 (veya belirli IP'ler)

3. Sunucuda:
   ```bash
   # Bağımlılıkları yükleyin
   pip install -r requirements.txt

   # Sunucuyu başlatın
   python server/server.py --host 0.0.0.0 --port 5000
   ```

4. İstemcilerde:
   - Sunucu IP: EC2 instance'ın **Public IP** adresi
   - Port: `5000`

> **Not:** AWS'de sunucu grafik arayüz gerektirmez, konsol uygulaması olarak çalışır.

## 🎮 Oyun Kuralları

### Gemiler
| Gemi | Boyut | Adet |
|------|-------|------|
| Amiral | 4 kare | 1 |
| Kruvazör | 3 kare | 2 |
| Muhrip | 2 kare | 3 |
| Denizaltı | 1 kare | 4 |

### Yerleştirme Kuralları
- Gemiler 10x10 alan dışına taşamaz
- Gemiler üst üste gelemez
- Yatay veya dikey yerleştirilebilir
- Rastgele yerleştirme seçeneği mevcuttur

### Oyun Akışı
1. İki oyuncu sunucuya bağlanır
2. Her oyuncu gemilerini yerleştirir ve "Hazır" der
3. İki oyuncu da hazır olunca oyun başlar
4. Oyuncu 1 başlar, sırayla atış yapılır
5. İsabet durumunda aynı oyuncu tekrar atar
6. Tüm gemileri önce batıran kazanır

### Tahta Göstergeleri
- 🟦 Boş kare (deniz)
- 🟩 Gemi (kendi tahtanızda)
- ⚪ Iskalama
- ❌ İsabet
- 🟥 Batmış gemi

## 🏗️ Mimari

```
İstemci 1  ←→  Sunucu  ←→  İstemci 2
  (PyQt5)      (TCP)       (PyQt5)
```

- **Sunucu:** Oyun mantığını yönetir, sıra kontrolü yapar, atışları doğrular
- **İstemci:** Kullanıcı arayüzünü gösterir, sunucuya komut gönderir
- **Protokol:** JSON formatında, her mesaj newline (`\n`) ile biter

## ⚠️ Bilinen Kısıtlar

- Sunucu aynı anda tek bir oyun odası yönetir (iki oyuncu)
- Gemi yerleştirmede sürükle-bırak yoktur (tıklama ile yerleştirme)
- Chat özelliği protokolde tanımlı fakat UI'de aktif değildir
- Sunucu yeniden başlatıldığında aktif oyunlar kaybolur

## 🛠️ Kullanılan Teknolojiler

- **Python 3.10+**
- **PyQt5** - Grafik arayüz
- **socket** - TCP ağ iletişimi
- **threading** - Çoklu iş parçacığı
- **JSON** - Mesaj formatı
