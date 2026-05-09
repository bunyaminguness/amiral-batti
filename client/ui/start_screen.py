"""
Amiral Battı - Başlangıç Ekranı
Oyuncu adı, sunucu IP ve port girişi.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFrame,
)
from PyQt5.QtCore import Qt, pyqtSignal

from common.constants import (
    DEFAULT_PORT, COLOR_BG_PANEL, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, COLOR_ACCENT, COLOR_GRID_LINE,
    COLOR_BUTTON_PRIMARY, COLOR_BUTTON_HOVER,
)


class StartScreen(QWidget):
    """Başlangıç ekranı."""

    connect_requested = pyqtSignal(str, str, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(0)
        layout.setContentsMargins(40, 30, 40, 30)

        card = QFrame()
        card.setFixedWidth(480)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {COLOR_BG_PANEL};
                border: 2px solid {COLOR_GRID_LINE};
                border-radius: 16px;
            }}
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(16)
        card_layout.setContentsMargins(36, 32, 36, 32)

        title = QLabel("⚓ AMİRAL BATTI ⚓")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_ACCENT};
                font-size: 32px;
                font-weight: bold;
                letter-spacing: 3px;
                padding: 10px;
                background: transparent;
                border: none;
            }}
        """)
        card_layout.addWidget(title)

        subtitle = QLabel("Bilgisayar Ağları Dersi Projesi")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_TEXT_SECONDARY};
                font-size: 13px;
                padding-bottom: 8px;
                background: transparent;
                border: none;
            }}
        """)
        card_layout.addWidget(subtitle)

        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet(
            f"background-color: {COLOR_GRID_LINE}; border: none; max-height: 1px;"
        )
        card_layout.addWidget(divider)

        desc = QLabel(
            "🚢 İki oyunculu strateji oyunu.\n"
            "Gemilerini yerleştir, rakibinin gemilerini bul ve batır!\n"
            "Tüm gemileri önce batıran kazanır."
        )
        desc.setAlignment(Qt.AlignCenter)
        desc.setWordWrap(True)
        desc.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_TEXT_SECONDARY};
                font-size: 12px;
                padding: 10px;
                background: transparent;
                border: none;
            }}
        """)
        card_layout.addWidget(desc)

        input_style = f"""
            QLineEdit {{
                color: {COLOR_TEXT_PRIMARY};
                background-color: #0d1b2a;
                border: 2px solid {COLOR_GRID_LINE};
                border-radius: 8px;
                padding: 10px 14px;
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border-color: {COLOR_ACCENT};
            }}
        """
        label_style = f"""
            QLabel {{
                color: {COLOR_TEXT_SECONDARY};
                font-size: 12px;
                font-weight: bold;
                padding-left: 4px;
                background: transparent;
                border: none;
            }}
        """

        name_label = QLabel("👤 Oyuncu Adı")
        name_label.setStyleSheet(label_style)
        card_layout.addWidget(name_label)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Adınızı girin...")
        self.name_input.setStyleSheet(input_style)
        card_layout.addWidget(self.name_input)

        ip_port_layout = QHBoxLayout()
        ip_port_layout.setSpacing(12)

        ip_container = QVBoxLayout()
        ip_label = QLabel("🌐 Sunucu IP")
        ip_label.setStyleSheet(label_style)
        ip_container.addWidget(ip_label)
        self.ip_input = QLineEdit()
        self.ip_input.setPlaceholderText("127.0.0.1 veya ::1")
        self.ip_input.setText("127.0.0.1")
        self.ip_input.setStyleSheet(input_style)
        ip_container.addWidget(self.ip_input)
        ip_port_layout.addLayout(ip_container, 2)

        port_container = QVBoxLayout()
        port_label = QLabel("🔌 Port")
        port_label.setStyleSheet(label_style)
        port_container.addWidget(port_label)
        self.port_input = QLineEdit()
        self.port_input.setPlaceholderText(str(DEFAULT_PORT))
        self.port_input.setText(str(DEFAULT_PORT))
        self.port_input.setStyleSheet(input_style)
        port_container.addWidget(self.port_input)
        ip_port_layout.addLayout(port_container, 1)

        card_layout.addLayout(ip_port_layout)
        card_layout.addSpacing(10)

        self.connect_btn = QPushButton("🔗  BAĞLAN")
        self.connect_btn.setFixedHeight(48)
        self.connect_btn.setCursor(Qt.PointingHandCursor)
        self.connect_btn.setStyleSheet(f"""
            QPushButton {{
                color: white;
                background-color: {COLOR_BUTTON_PRIMARY};
                border: none;
                border-radius: 10px;
                font-size: 16px;
                font-weight: bold;
                letter-spacing: 2px;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BUTTON_HOVER};
            }}
            QPushButton:pressed {{
                background-color: #0d47a1;
            }}
            QPushButton:disabled {{
                background-color: #37474f;
                color: #78909c;
            }}
        """)
        self.connect_btn.clicked.connect(self._on_connect)
        card_layout.addWidget(self.connect_btn)

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_TEXT_SECONDARY};
                font-size: 12px;
                padding: 5px;
                background: transparent;
                border: none;
            }}
        """)
        card_layout.addWidget(self.status_label)

        layout.addWidget(card, alignment=Qt.AlignCenter)

    def _on_connect(self):
        name = self.name_input.text().strip()
        host = self.ip_input.text().strip()
        port_text = self.port_input.text().strip()

        if not name:
            self.set_status("⚠️ Lütfen bir isim girin.", error=True)
            return

        if not host:
            host = "127.0.0.1"

        try:
            port = int(port_text) if port_text else DEFAULT_PORT
        except ValueError:
            self.set_status("⚠️ Geçersiz port numarası.", error=True)
            return

        self.connect_btn.setEnabled(False)
        self.set_status("⏳ Bağlanılıyor...")
        self.connect_requested.emit(name, host, port)

    def set_status(self, text: str, error: bool = False):
        color = "#ef5350" if error else COLOR_ACCENT
        self.status_label.setText(text)
        self.status_label.setStyleSheet(f"""
            QLabel {{
                color: {color};
                font-size: 12px;
                padding: 5px;
                background: transparent;
                border: none;
            }}
        """)
        if error:
            self.connect_btn.setEnabled(True)

    def reset(self):
        self.connect_btn.setEnabled(True)
        self.status_label.setText("")
