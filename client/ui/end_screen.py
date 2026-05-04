"""
Amiral Battı - Bitiş Ekranı
Kazanma/kaybetme durumu, tekrar oynama ve çıkış seçenekleri.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QFrame, QSpacerItem, QSizePolicy,
)
from PyQt5.QtCore import Qt, pyqtSignal

from common.constants import (
    COLOR_BG_PANEL, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    COLOR_ACCENT, COLOR_GRID_LINE, COLOR_BUTTON_PRIMARY,
    COLOR_BUTTON_HOVER, COLOR_SUCCESS, COLOR_DANGER,
)


class EndScreen(QWidget):
    """Oyun sonu ekranı."""

    play_again_requested = pyqtSignal()
    main_menu_requested = pyqtSignal()
    quit_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        """UI oluştur."""
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(40, 40, 40, 40)

        # ─── Kart ───
        card = QFrame()
        card.setFixedWidth(460)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {COLOR_BG_PANEL};
                border: 2px solid {COLOR_GRID_LINE};
                border-radius: 20px;
            }}
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(16)
        card_layout.setContentsMargins(40, 36, 40, 36)

        # Sonuç ikonu
        self.icon_label = QLabel("🏆")
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setStyleSheet("""
            QLabel {
                font-size: 72px;
                background: transparent;
                border: none;
            }
        """)
        card_layout.addWidget(self.icon_label)

        # Sonuç mesajı
        self.result_label = QLabel("KAZANDIN!")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_SUCCESS};
                font-size: 36px;
                font-weight: bold;
                letter-spacing: 4px;
                background: transparent;
                border: none;
            }}
        """)
        card_layout.addWidget(self.result_label)

        # Alt mesaj
        self.sub_label = QLabel("Tebrikler! Tüm rakip gemilerini batırdın.")
        self.sub_label.setAlignment(Qt.AlignCenter)
        self.sub_label.setWordWrap(True)
        self.sub_label.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_TEXT_SECONDARY};
                font-size: 14px;
                padding: 8px;
                background: transparent;
                border: none;
            }}
        """)
        card_layout.addWidget(self.sub_label)

        card_layout.addSpacing(12)

        # Ayırıcı
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet(
            f"background-color: {COLOR_GRID_LINE}; border: none; max-height: 1px;"
        )
        card_layout.addWidget(divider)

        card_layout.addSpacing(12)

        btn_style_primary = f"""
            QPushButton {{
                color: white;
                background-color: {COLOR_BUTTON_PRIMARY};
                border: none;
                border-radius: 10px;
                padding: 12px;
                font-size: 15px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BUTTON_HOVER};
            }}
        """
        btn_style_secondary = f"""
            QPushButton {{
                color: {COLOR_TEXT_SECONDARY};
                background-color: transparent;
                border: 2px solid {COLOR_GRID_LINE};
                border-radius: 10px;
                padding: 10px;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                border-color: {COLOR_ACCENT};
                color: {COLOR_ACCENT};
            }}
        """

        # Tekrar oyna
        play_again_btn = QPushButton("🔄  Tekrar Oyna")
        play_again_btn.setCursor(Qt.PointingHandCursor)
        play_again_btn.setStyleSheet(btn_style_primary)
        play_again_btn.clicked.connect(self.play_again_requested.emit)
        card_layout.addWidget(play_again_btn)

        # Ana menüye dön
        menu_btn = QPushButton("🏠  Ana Menüye Dön")
        menu_btn.setCursor(Qt.PointingHandCursor)
        menu_btn.setStyleSheet(btn_style_secondary)
        menu_btn.clicked.connect(self.main_menu_requested.emit)
        card_layout.addWidget(menu_btn)

        # Çıkış
        quit_btn = QPushButton("🚪  Çıkış")
        quit_btn.setCursor(Qt.PointingHandCursor)
        quit_btn.setStyleSheet(btn_style_secondary)
        quit_btn.clicked.connect(self.quit_requested.emit)
        card_layout.addWidget(quit_btn)

        layout.addWidget(card, alignment=Qt.AlignCenter)

    def show_result(self, won: bool):
        """Sonucu göster."""
        if won:
            self.icon_label.setText("🏆")
            self.result_label.setText("KAZANDIN!")
            self.result_label.setStyleSheet(f"""
                QLabel {{
                    color: {COLOR_SUCCESS};
                    font-size: 36px;
                    font-weight: bold;
                    letter-spacing: 4px;
                    background: transparent;
                    border: none;
                }}
            """)
            self.sub_label.setText(
                "Tebrikler! Tüm rakip gemilerini batırdın. 🎉"
            )
        else:
            self.icon_label.setText("💀")
            self.result_label.setText("KAYBETTİN!")
            self.result_label.setStyleSheet(f"""
                QLabel {{
                    color: {COLOR_DANGER};
                    font-size: 36px;
                    font-weight: bold;
                    letter-spacing: 4px;
                    background: transparent;
                    border: none;
                }}
            """)
            self.sub_label.setText(
                "Rakibin tüm gemilerini batırdı. Bir dahaki sefere! 💪"
            )
