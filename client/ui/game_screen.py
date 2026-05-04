"""
Amiral Battı - Oyun Ekranı
Gemi yerleştirme ve savaş aşamalarını içerir.
Sol: Kendi alanım, Sağ: Rakip alanı.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QListWidget, QListWidgetItem,
    QMessageBox, QSizePolicy,
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor

from common.constants import (
    BOARD_SIZE, SHIP_DEFINITIONS, COLUMN_LABELS,
    CELL_EMPTY, CELL_SHIP,
    COLOR_BG_DARK, COLOR_BG_PANEL, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, COLOR_ACCENT, COLOR_GRID_LINE,
    COLOR_BUTTON_PRIMARY, COLOR_BUTTON_HOVER,
    COLOR_PLACEMENT_VALID, COLOR_PLACEMENT_INVALID,
    COLOR_SUCCESS, COLOR_WARNING, COLOR_DANGER,
    COLOR_HEADER_BG, COLOR_SELECTED_SHIP,
)
from client.ui.widgets import BoardWidget, StatusLabel, GameLogWidget


class GameScreen(QWidget):
    """
    Ana oyun ekranı. İki aşama: yerleştirme ve savaş.
    """

    attack_requested = pyqtSignal(int, int)
    ships_placed = pyqtSignal(list)
    player_ready = pyqtSignal()

    def __init__(self, game_state, parent=None):
        super().__init__(parent)
        self.game_state = game_state
        self.placement_mode = True
        self.current_ship_index = 0
        self.horizontal = True
        self.ships_to_place = []

        self._build_ship_list()
        self._init_ui()

    def _build_ship_list(self):
        """Yerleştirilecek gemi listesini oluştur."""
        self.ships_to_place = []
        counter = 0
        for name, size, count in SHIP_DEFINITIONS:
            for idx in range(count):
                counter += 1
                self.ships_to_place.append({
                    "id": f"{name[0]}{counter}",
                    "name": name,
                    "size": size,
                    "placed": False,
                })

    def _init_ui(self):
        """UI oluştur."""
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(16, 10, 16, 10)

        # ─── Başlık ───
        title = QLabel("⚓ AMİRAL BATTI ⚓")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_ACCENT};
                font-size: 26px;
                font-weight: bold;
                letter-spacing: 3px;
                padding: 8px;
            }}
        """)
        main_layout.addWidget(title)

        # ─── Durum çubuğu ───
        self.status_label = StatusLabel("Gemilerini yerleştir!")
        main_layout.addWidget(self.status_label)

        # ─── Orta alan: Tahtalar + Panel ───
        center_layout = QHBoxLayout()
        center_layout.setSpacing(16)

        # Sol tahta - BENİM ALANIM
        self.my_board = BoardWidget("🚢 BENİM ALANIM", show_ships=True)
        self.my_board.cell_clicked.connect(self._on_my_board_click)
        self.my_board.cell_hovered.connect(self._on_my_board_hover)
        self.my_board.cell_hover_left.connect(
            self._on_my_board_hover_leave
        )
        center_layout.addWidget(self.my_board)

        # Orta panel (yerleştirme kontrolleri)
        self.placement_panel = self._create_placement_panel()
        center_layout.addWidget(self.placement_panel)

        # Sağ tahta - RAKIP ALANI
        self.opponent_board = BoardWidget("🎯 RAKIP ALANI", show_ships=False)
        self.opponent_board.cell_clicked.connect(self._on_opponent_board_click)
        center_layout.addWidget(self.opponent_board)

        main_layout.addLayout(center_layout)

        # ─── Log alanı ───
        self.game_log = GameLogWidget()
        main_layout.addWidget(self.game_log)

    def _create_placement_panel(self) -> QFrame:
        """Gemi yerleştirme panelini oluştur."""
        panel = QFrame()
        panel.setFixedWidth(200)
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLOR_BG_PANEL};
                border: 1px solid {COLOR_GRID_LINE};
                border-radius: 10px;
            }}
        """)
        layout = QVBoxLayout(panel)
        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)

        # Panel başlığı
        lbl = QLabel("📦 Gemi Yerleştirme")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_TEXT_PRIMARY};
                font-size: 13px;
                font-weight: bold;
                border: none;
            }}
        """)
        layout.addWidget(lbl)

        # Gemi listesi
        self.ship_list = QListWidget()
        self.ship_list.setStyleSheet(f"""
            QListWidget {{
                color: {COLOR_TEXT_PRIMARY};
                background-color: #0d1b2a;
                border: 1px solid {COLOR_GRID_LINE};
                border-radius: 6px;
                font-size: 12px;
                padding: 4px;
            }}
            QListWidget::item {{
                padding: 4px 6px;
                border-radius: 3px;
            }}
            QListWidget::item:selected {{
                background-color: {COLOR_BUTTON_PRIMARY};
            }}
        """)
        self.ship_list.currentRowChanged.connect(
            self._on_ship_selected
        )
        layout.addWidget(self.ship_list)

        # Yön göstergesi
        self.direction_label = QLabel("Yön: Yatay →")
        self.direction_label.setAlignment(Qt.AlignCenter)
        self.direction_label.setStyleSheet(f"""
            QLabel {{
                color: {COLOR_ACCENT};
                font-size: 12px;
                font-weight: bold;
                border: none;
            }}
        """)
        layout.addWidget(self.direction_label)

        btn_style = f"""
            QPushButton {{
                color: white;
                background-color: {COLOR_BUTTON_PRIMARY};
                border: none;
                border-radius: 6px;
                padding: 8px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BUTTON_HOVER};
            }}
            QPushButton:disabled {{
                background-color: #37474f;
                color: #78909c;
            }}
        """

        # Döndür butonu
        self.rotate_btn = QPushButton("🔄 Döndür")
        self.rotate_btn.setStyleSheet(btn_style)
        self.rotate_btn.setCursor(Qt.PointingHandCursor)
        self.rotate_btn.clicked.connect(self._on_rotate)
        layout.addWidget(self.rotate_btn)

        # Rastgele yerleştir
        self.random_btn = QPushButton("🎲 Rastgele")
        self.random_btn.setStyleSheet(btn_style)
        self.random_btn.setCursor(Qt.PointingHandCursor)
        self.random_btn.clicked.connect(self._on_random)
        layout.addWidget(self.random_btn)

        # Temizle
        self.clear_btn = QPushButton("🗑️ Temizle")
        self.clear_btn.setStyleSheet(btn_style)
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        self.clear_btn.clicked.connect(self._on_clear)
        layout.addWidget(self.clear_btn)

        layout.addStretch()

        # Hazır butonu
        self.ready_btn = QPushButton("✅ HAZIRIM")
        self.ready_btn.setFixedHeight(40)
        self.ready_btn.setCursor(Qt.PointingHandCursor)
        self.ready_btn.setStyleSheet(f"""
            QPushButton {{
                color: white;
                background-color: #2e7d32;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #388e3c;
            }}
            QPushButton:disabled {{
                background-color: #37474f;
                color: #78909c;
            }}
        """)
        self.ready_btn.setEnabled(False)
        self.ready_btn.clicked.connect(self._on_ready)
        layout.addWidget(self.ready_btn)

        # ARTIK her şey tanımlı, güvenle yenileyebiliriz
        self._refresh_ship_list()

        return panel

    def _refresh_ship_list(self):
        """Gemi listesini güncelle."""
        self.ship_list.clear()
        for ship in self.ships_to_place:
            status = "✅" if ship["placed"] else "⬜"
            blocks = "■" * ship["size"]
            text = f"{status} {ship['name']} ({blocks})"
            item = QListWidgetItem(text)
            if ship["placed"]:
                item.setForeground(QColor(COLOR_SUCCESS))
            self.ship_list.addItem(item)

        # İlk yerleştirilmemiş gemiyi seç
        for i, ship in enumerate(self.ships_to_place):
            if not ship["placed"]:
                self.ship_list.setCurrentRow(i)
                self.current_ship_index = i
                break

        # Tüm gemiler yerleştirildi mi?
        all_placed = all(s["placed"] for s in self.ships_to_place)
        self.ready_btn.setEnabled(all_placed)

    def _on_ship_selected(self, row: int):
        """Gemi listesinden bir gemi seçildi."""
        if 0 <= row < len(self.ships_to_place):
            self.current_ship_index = row

    def _on_rotate(self):
        """Gemi yönünü değiştir."""
        self.horizontal = not self.horizontal
        direction = "Yatay →" if self.horizontal else "Dikey ↓"
        self.direction_label.setText(f"Yön: {direction}")

    def _on_random(self):
        """Gemileri rastgele yerleştir."""
        self.game_state.random_placement()
        for ship in self.ships_to_place:
            ship["placed"] = True
        self._refresh_ship_list()
        self.my_board.update_board(self.game_state.placement_board)
        self.game_log.add_log("🎲 Gemiler rastgele yerleştirildi.")

    def _on_clear(self):
        """Tüm yerleştirmeleri temizle."""
        self.game_state.clear_placement()
        for ship in self.ships_to_place:
            ship["placed"] = False
        self._refresh_ship_list()
        self.my_board.update_board(self.game_state.placement_board)
        self.game_log.add_log("🗑️ Tüm gemiler kaldırıldı.")

    def _on_ready(self):
        """Hazır butonu."""
        all_placed = all(s["placed"] for s in self.ships_to_place)
        if not all_placed:
            return

        self.game_state.finalize_placement()
        ships_data = self.game_state.get_ships_data()
        self.ships_placed.emit(ships_data)
        self.player_ready.emit()

        self.placement_mode = False
        self.placement_panel.setVisible(False)

        self.my_board.set_all_clickable(False)
        self.my_board.clear_highlights()
        self.my_board.update_board(self.game_state.my_board)

        self.status_label.setText("⏳ Rakibin hazır olması bekleniyor...")
        self.game_log.add_log("✅ Gemilerin yerleştirildi. Rakip bekleniyor...")

    def _on_my_board_click(self, row: int, col: int):
        """Kendi tahtama tıklama (yerleştirme modu)."""
        if not self.placement_mode:
            return

        if self.current_ship_index >= len(self.ships_to_place):
            return

        ship = self.ships_to_place[self.current_ship_index]
        if ship["placed"]:
            return

        size = ship["size"]
        if self.game_state.can_place_ship(row, col, size, self.horizontal):
            success = self.game_state.place_ship(
                ship["id"], ship["name"],
                row, col, size, self.horizontal,
            )
            if success:
                ship["placed"] = True
                self._refresh_ship_list()
                self.my_board.update_board(self.game_state.placement_board)
                self.my_board.clear_highlights()

                direction = "yatay" if self.horizontal else "dikey"
                coord = f"{COLUMN_LABELS[col]}{row + 1}"
                self.game_log.add_log(
                    f"🚢 {ship['name']} → {coord} ({direction})"
                )

    def _on_my_board_hover(self, row: int, col: int):
        """Kendi tahtam üzerinde fare gezinme (yerleştirme önizleme)."""
        if not self.placement_mode:
            return

        self.my_board.clear_highlights()

        if self.current_ship_index >= len(self.ships_to_place):
            return
        ship = self.ships_to_place[self.current_ship_index]
        if ship["placed"]:
            return

        size = ship["size"]
        can_place = self.game_state.can_place_ship(
            row, col, size, self.horizontal,
        )

        cells = []
        for i in range(size):
            r = row if self.horizontal else row + i
            c = col + i if self.horizontal else col
            if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                cells.append((r, c))

        color = COLOR_PLACEMENT_VALID if can_place else COLOR_PLACEMENT_INVALID
        for r, c in cells:
            self.my_board.cells[r][c].set_highlight(color)

    def _on_my_board_hover_leave(self):
        """Fare tahtadan ayrıldı."""
        if self.placement_mode:
            self.my_board.clear_highlights()

    def _on_opponent_board_click(self, row: int, col: int):
        """Rakip tahtasına tıklama (saldırı)."""
        if self.placement_mode:
            return
        if not self.game_state.is_my_turn:
            return
        if self.game_state.game_over:
            return
        if self.game_state.already_attacked(row, col):
            self.game_log.add_log("⚠️ Bu kareye zaten atış yaptın!")
            return

        self.attack_requested.emit(row, col)

    # ─── Dış güncellemeler ───

    def start_game(self, my_turn: bool):
        """Oyun başladı."""
        self.placement_mode = False
        self.placement_panel.setVisible(False)
        self.game_state.game_started = True
        self.game_state.is_my_turn = my_turn
        self._update_turn_display()

        if my_turn:
            self.opponent_board.set_clickable_for_empty(True)
        else:
            self.opponent_board.set_all_clickable(False)

        self.game_log.add_log("🎮 Oyun başladı!")

    def update_after_attack(
        self, attacker_id, row, col, result, sunk_ship, next_turn,
    ):
        """Saldırı sonucunu UI'ye yansıt."""
        coord = f"{COLUMN_LABELS[col]}{row + 1}"
        my_id = self.game_state.player_id

        if attacker_id == my_id:
            # Benim atışım
            self.opponent_board.update_board(self.game_state.opponent_board)
            if result == "miss":
                self.game_log.add_log(f"💨 {coord}: Iska!")
            elif result == "hit":
                self.game_log.add_log(f"💥 {coord}: İsabet!")
            elif result == "sunk":
                self.game_log.add_log(
                    f"🔥 {coord}: İsabet! {sunk_ship} battı!"
                )
        else:
            # Rakibin atışı
            self.my_board.update_board(self.game_state.my_board)
            if result == "miss":
                self.game_log.add_log(f"🌊 Rakip {coord}: Iska!")
            elif result == "hit":
                self.game_log.add_log(f"⚠️ Rakip {coord}: İsabet!")
            elif result == "sunk":
                self.game_log.add_log(
                    f"💀 Rakip {coord}: {sunk_ship} battı!"
                )

        # Sıra güncelle
        self.game_state.is_my_turn = (next_turn == my_id)
        self._update_turn_display()

        if self.game_state.is_my_turn:
            self.opponent_board.set_clickable_for_empty(True)
        else:
            self.opponent_board.set_all_clickable(False)

    def _update_turn_display(self):
        """Sıra bilgisini güncelle."""
        if self.game_state.is_my_turn:
            self.status_label.setText("🎯 Sıra sende! Rakip alanına tıkla.")
            self.status_label.setStyleSheet(f"""
                QLabel {{
                    color: {COLOR_SUCCESS};
                    font-size: 16px;
                    font-weight: bold;
                    padding: 10px;
                    background-color: {COLOR_HEADER_BG};
                    border: 2px solid {COLOR_SUCCESS};
                    border-radius: 6px;
                    min-height: 30px;
                }}
            """)
        else:
            self.status_label.setText("⏳ Rakip oynuyor...")
            self.status_label.setStyleSheet(f"""
                QLabel {{
                    color: {COLOR_WARNING};
                    font-size: 16px;
                    font-weight: bold;
                    padding: 10px;
                    background-color: {COLOR_HEADER_BG};
                    border: 2px solid {COLOR_WARNING};
                    border-radius: 6px;
                    min-height: 30px;
                }}
            """)

    def set_status(self, text: str):
        """Durum metnini güncelle."""
        self.status_label.setText(text)

    def enable_placement(self):
        """Yerleştirme moduna geç (yeniden oynarken)."""
        self.placement_mode = True
        self._build_ship_list()
        self._refresh_ship_list()
        self.placement_panel.setVisible(True)
        self.my_board.reset()
        self.opponent_board.reset()
        self.my_board.set_all_clickable(True)
        self.game_log.clear()
        self.status_label.setText("🚢 Gemilerini yerleştir!")
        self.status_label.setStyleSheet(f"""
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
