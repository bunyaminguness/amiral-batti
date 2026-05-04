"""
Amiral Battı - Ortak Sabitler
Oyun tahtası boyutları, gemi tanımları ve renk kodları.
"""

# ─── Tahta Boyutları ───
BOARD_SIZE = 10

# ─── Sütun Başlıkları (Türkçe alfabe) ───
COLUMN_LABELS = ["A", "B", "C", "Ç", "D", "E", "F", "G", "Ğ", "H"]

# ─── Satır Başlıkları ───
ROW_LABELS = [str(i) for i in range(1, BOARD_SIZE + 1)]

# ─── Gemi Tanımları ───
# Her gemi: (gemi_adı, boyut, adet)
SHIP_DEFINITIONS = [
    ("Amiral", 4, 1),
    ("Kruvazör", 3, 2),
    ("Muhrip", 2, 3),
    ("Denizaltı", 1, 4),
]

# Toplam gemi sayısı
TOTAL_SHIP_COUNT = sum(count for _, _, count in SHIP_DEFINITIONS)

# Toplam kaplanan kare sayısı
TOTAL_SHIP_CELLS = sum(size * count for _, size, count in SHIP_DEFINITIONS)

# ─── Hücre Durumları ───
CELL_EMPTY = 0       # Boş kare
CELL_SHIP = 1        # Gemi var
CELL_MISS = 2        # Iskalama
CELL_HIT = 3         # İsabet
CELL_SUNK = 4        # Batmış gemi parçası

# ─── Atış Sonuçları ───
RESULT_MISS = "miss"
RESULT_HIT = "hit"
RESULT_SUNK = "sunk"

# ─── Ağ Ayarları ───
DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 5000
BUFFER_SIZE = 4096
ENCODING = "utf-8"
MESSAGE_DELIMITER = "\n"

# ─── UI Renkleri ───
COLOR_WATER = "#1a3a5c"          # Koyu mavi - deniz
COLOR_WATER_LIGHT = "#2a5a8c"    # Açık deniz
COLOR_SHIP = "#4a7a4a"           # Yeşil-gri - gemi
COLOR_SHIP_HOVER = "#5a9a5a"     # Gemi üzerine gelince
COLOR_MISS = "#5ba3d9"           # Açık mavi - ıska
COLOR_HIT = "#e04040"            # Kırmızı - isabet
COLOR_SUNK = "#8b0000"           # Koyu kırmızı - batık
COLOR_GRID_LINE = "#2c5f8a"      # Izgara çizgisi
COLOR_HEADER_BG = "#0d253f"      # Başlık arka planı
COLOR_BG_DARK = "#0a1929"        # Ana arka plan
COLOR_BG_PANEL = "#132f4c"       # Panel arka planı
COLOR_TEXT_PRIMARY = "#ffffff"    # Ana metin
COLOR_TEXT_SECONDARY = "#b0c4de"  # İkincil metin
COLOR_ACCENT = "#4fc3f7"         # Vurgu rengi
COLOR_SUCCESS = "#66bb6a"        # Başarı yeşili
COLOR_WARNING = "#ffa726"        # Uyarı turuncusu
COLOR_DANGER = "#ef5350"         # Tehlike kırmızısı
COLOR_BUTTON_PRIMARY = "#1976d2" # Birincil buton
COLOR_BUTTON_HOVER = "#1565c0"   # Buton hover
COLOR_PLACEMENT_VALID = "#4caf50"  # Geçerli yerleştirme
COLOR_PLACEMENT_INVALID = "#f44336"  # Geçersiz yerleştirme
COLOR_SELECTED_SHIP = "#ffeb3b"  # Seçili gemi

# ─── Kare Boyutu (piksel) ───
CELL_SIZE = 38
HEADER_CELL_SIZE = 30
