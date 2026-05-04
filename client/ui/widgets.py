"""
Amiral Battı - Özel Qt Widget'ları
Oyun tahtası grid'i ve kare widget'ları.
"""

from PyQt5.QtWidgets import (
    QWidget, QGridLayout, QLabel, QSizePolicy, QFrame,
)
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from PyQt5.QtGui import QPainter, QColor, QFont, QPen, QBrush

from common.constants import (
    BOARD_SIZE, COLUMN_LABELS, ROW_LABELS,
    CELL_EMPTY, CELL_SHIP, CELL_MISS, CELL_HIT, CELL_SUNK,
    CELL_SIZE, HEADER_CELL_SIZE,
    COLOR_WATER, COLOR_WATER_LIGHT, COLOR_SHIP, COLOR_SHIP_HOVER,
    COLOR_MISS, COLOR_HIT, COLOR_SUNK, COLOR_GRID_LINE,
    COLOR_HEADER_BG, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    COLOR_PLACEMENT_VALID, COLOR_PLACEMENT_INVALID,
)


class CellWidget(QWidget):
    """
    Tek bir tahta karesini temsil eden özel widget.
    Tıklama, hover efektleri ve durum renklendirmesi sağlar.
    """

    clicked = pyqtSignal(int, int)  # (satır, sütun)
    hovered = pyqtSignal(int, int)
    hover_left = pyqtSignal()

    def __init__(self, row: int, col: int, parent=None):
        super().__init__(parent)
        self.row = row
        self.col = col
        self.cell_state = CELL_EMPTY
        self.is_clickable = False
        self.is_hover = False
        self.show_ship = False   # Kendi gemilerimi göster
        self.highlight_color: str | None = None  # Yerleştirme önizleme rengi

        self.setFixedSize(CELL_SIZE, CELL_SIZE)
        self.setMouseTracking(True)
        self.setCursor(Qt.ArrowCursor)

    def set_state(self, state: int):
        """Kare durumunu ayarla ve yeniden çiz."""
        self.cell_state = state
        self.update()

    def set_clickable(self, clickable: bool):
        """Tıklanabilirliği ayarla."""
        self.is_clickable = clickable
        if clickable:
            self.setCursor(Qt.PointingHandCursor)
        else:
            self.setCursor(Qt.ArrowCursor)

    def set_highlight(self, color: str | None):
        """Yerleştirme önizleme rengini ayarla."""
        self.highlight_color = color
        self.update()

    def paintEvent(self, event):
        """Kareyi çiz."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        # Arka plan rengi
        if self.highlight_color:
            bg_color = QColor(self.highlight_color)
        elif self.cell_state == CELL_SUNK:
            bg_color = QColor(COLOR_SUNK)
        elif self.cell_state == CELL_HIT:
            bg_color = QColor(COLOR_HIT)
        elif self.cell_state == CELL_MISS:
            bg_color = QColor(COLOR_MISS)
        elif self.cell_state == CELL_SHIP and self.show_ship:
            if self.is_hover and self.is_clickable:
                bg_color = QColor(COLOR_SHIP_HOVER)
            else:
                bg_color = QColor(COLOR_SHIP)
        elif self.is_hover and self.is_clickable:
            bg_color = QColor(COLOR_WATER_LIGHT)
        else:
            bg_color = QColor(COLOR_WATER)

        # Arka planı doldur
        painter.setBrush(QBrush(bg_color))
        painter.setPen(QPen(QColor(COLOR_GRID_LINE), 1))
        painter.drawRect(0, 0, w - 1, h - 1)

        # İsabet işareti (X)
        if self.cell_state in (CELL_HIT, CELL_SUNK):
            painter.setPen(QPen(QColor("#ffffff"), 3))
            margin = 8
            painter.drawLine(margin, margin, w - margin, h - margin)
            painter.drawLine(w - margin, margin, margin, h - margin)

        # Iskalama işareti (nokta)
        if self.cell_state == CELL_MISS:
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(QColor("#ffffff")))
            center = w // 2
            painter.drawEllipse(center - 4, center - 4, 8, 8)

        painter.end()

    def enterEvent(self, event):
        """Fare girdiğinde."""
        self.is_hover = True
        if self.is_clickable:
            self.hovered.emit(self.row, self.col)
        self.update()

    def leaveEvent(self, event):
        """Fare çıktığında."""
        self.is_hover = False
        self.hover_left.emit()
        self.update()

    def mousePressEvent(self, event):
        """Tıklama."""
        if event.button() == Qt.LeftButton and self.is_clickable:
            self.clicked.emit(self.row, self.col)


class BoardWidget(QWidget):
    """
    10x10 oyun tahtası widget'ı.
    Sütun/satır başlıkları ve hücre grid'i içerir.
    """

    cell_clicked = pyqtSignal(int, int)
    cell_hovered = pyqtSignal(int, int)
    cell_hover_left = pyqtSignal()

    def __init__(self, title: str, show_ships: bool = False, parent=None):
        super().__init__(parent)
        self.title = title
        self.show_ships = show_ships
        self.cells: list[list[CellWidget]] = []

        self._init_ui()

    def _init_ui(self):
        """UI'yi oluştur."""
        main_layout = QGridLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Başlık
        title_label = QLabel(self.title)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_TEXT_PRIMARY};
                font-size: 14px;
                font-weight: bold;
                padding: 6px;
                background-color: {COLOR_HEADER_BG};
                border: 1px solid {COLOR_GRID_LINE};
                border-radius: 4px;
            }}
        """)
        main_layout.addWidget(title_label, 0, 0, 1, BOARD_SIZE + 1)

        # Sütun başlıkları
        for c in range(BOARD_SIZE):
            lbl = QLabel(COLUMN_LABELS[c])
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setFixedSize(CELL_SIZE, HEADER_CELL_SIZE)
            lbl.setStyleSheet(f"""
                QLabel {{
                    color: {COLOR_TEXT_SECONDARY};
                    font-size: 12px;
                    font-weight: bold;
                    background-color: {COLOR_HEADER_BG};
                    border: 1px solid {COLOR_GRID_LINE};
                }}
            """)
            main_layout.addWidget(lbl, 1, c + 1)

        # Satır başlıkları ve hücreler
        self.cells = []
        for r in range(BOARD_SIZE):
            row_cells = []
            # Satır başlığı
            lbl = QLabel(ROW_LABELS[r])
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setFixedSize(HEADER_CELL_SIZE, CELL_SIZE)
            lbl.setStyleSheet(f"""
                QLabel {{
                    color: {COLOR_TEXT_SECONDARY};
                    font-size: 12px;
                    font-weight: bold;
                    background-color: {COLOR_HEADER_BG};
                    border: 1px solid {COLOR_GRID_LINE};
                }}
            """)
            main_layout.addWidget(lbl, r + 2, 0)

            for c in range(BOARD_SIZE):
                cell = CellWidget(r, c)
                cell.show_ship = self.show_ships
                cell.clicked.connect(self._on_cell_clicked)
                cell.hovered.connect(self._on_cell_hovered)
                cell.hover_left.connect(self._on_cell_hover_left)
                main_layout.addWidget(cell, r + 2, c + 1)
                row_cells.append(cell)

            self.cells.append(row_cells)

    def _on_cell_clicked(self, row: int, col: int):
        self.cell_clicked.emit(row, col)

    def _on_cell_hovered(self, row: int, col: int):
        self.cell_hovered.emit(row, col)

    def _on_cell_hover_left(self):
        self.cell_hover_left.emit()

    def update_board(self, board_data: list[list[int]]):
        """Tahta verisinden hücreleri güncelle."""
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                self.cells[r][c].set_state(board_data[r][c])

    def set_all_clickable(self, clickable: bool):
        """Tüm hücrelerin tıklanabilirliğini ayarla."""
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                self.cells[r][c].set_clickable(clickable)

    def set_clickable_for_empty(self, clickable: bool):
        """Sadece boş (atış yapılmamış) hücreleri tıklanabilir yap."""
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                cell = self.cells[r][c]
                if cell.cell_state == CELL_EMPTY:
                    cell.set_clickable(clickable)
                else:
                    cell.set_clickable(False)

    def clear_highlights(self):
        """Tüm önizleme renklerini temizle."""
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                self.cells[r][c].set_highlight(None)

    def reset(self):
        """Tahtayı sıfırla."""
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                self.cells[r][c].set_state(CELL_EMPTY)
                self.cells[r][c].set_clickable(False)
                self.cells[r][c].set_highlight(None)


class StatusLabel(QLabel):
    """Durum bilgisi göstermek için özelleştirilmiş etiket."""

    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_TEXT_PRIMARY};
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                background-color: {COLOR_HEADER_BG};
                border: 1px solid {COLOR_GRID_LINE};
                border-radius: 6px;
                min-height: 30px;
            }}
        """)


class GameLogWidget(QWidget):
    """Oyun loglarını gösteren widget."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        from PyQt5.QtWidgets import QVBoxLayout, QTextEdit

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("📋 Oyun Logu")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_TEXT_PRIMARY};
                font-size: 13px;
                font-weight: bold;
                padding: 5px;
                background-color: {COLOR_HEADER_BG};
                border: 1px solid {COLOR_GRID_LINE};
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }}
        """)
        layout.addWidget(title)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet(f"""
            QTextEdit {{
                color: {COLOR_TEXT_SECONDARY};
                font-size: 12px;
                font-family: 'Consolas', 'Courier New', monospace;
                background-color: #0d1b2a;
                border: 1px solid {COLOR_GRID_LINE};
                border-top: none;
                border-bottom-left-radius: 6px;
                border-bottom-right-radius: 6px;
                padding: 6px;
            }}
        """)
        self.log_text.setMaximumHeight(150)
        layout.addWidget(self.log_text)

    def add_log(self, message: str):
        """Log mesajı ekle."""
        self.log_text.append(message)
        # Otomatik aşağı kaydır
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def clear(self):
        """Logları temizle."""
        self.log_text.clear()
