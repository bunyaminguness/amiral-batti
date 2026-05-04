"""
Amiral Battı - İstemci Ana Uygulama
QStackedWidget ile ekranlar arası geçiş ve ağ olayı yönetimi.

Kullanım:
    python client/main.py
"""

import sys
import os

# Proje kökünü Python path'ine ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PyQt5.QtCore import Qt, QMetaObject, Q_ARG
from PyQt5.QtGui import QFont

from common.constants import (
    COLOR_BG_DARK, COLOR_TEXT_PRIMARY,
)
from common.protocol import (
    create_client_hello, create_place_ships,
    create_player_ready, create_attack,
    create_play_again_request,
    MSG_PLAYER_ASSIGNED, MSG_OPPONENT_JOINED, MSG_GAME_START,
    MSG_ATTACK_RESULT, MSG_GAME_OVER, MSG_OPPONENT_DISCONNECTED,
    MSG_WAITING, MSG_ERROR, MSG_RESET_GAME, MSG_OPPONENT_READY,
    MSG_PLAY_AGAIN_RESPONSE,
)
from client.network import NetworkClient
from client.game_state import GameState
from client.ui.start_screen import StartScreen
from client.ui.game_screen import GameScreen
from client.ui.end_screen import EndScreen


class MainWindow(QMainWindow):
    """Ana pencere. Ekran akışını ve ağ olaylarını yönetir."""

    SCREEN_START = 0
    SCREEN_GAME = 1
    SCREEN_END = 2

    def __init__(self):
        super().__init__()
        self.setWindowTitle("⚓ Amiral Battı")
        self.setMinimumSize(1100, 750)

        # Arka plan stili
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {COLOR_BG_DARK};
            }}
            QWidget {{
                background-color: {COLOR_BG_DARK};
                color: {COLOR_TEXT_PRIMARY};
            }}
        """)

        # Oyun durumu
        self.game_state = GameState()

        # Ağ istemcisi
        self.network = NetworkClient(self)
        self.network.connected.connect(self._on_connected)
        self.network.disconnected.connect(self._on_disconnected)
        self.network.connection_error.connect(self._on_connection_error)
        self.network.message_received.connect(self._on_message)

        # Ekranlar
        self.stacked = QStackedWidget()
        self.setCentralWidget(self.stacked)

        self.start_screen = StartScreen()
        self.start_screen.connect_requested.connect(self._on_connect_request)
        self.stacked.addWidget(self.start_screen)

        self.game_screen = GameScreen(self.game_state)
        self.game_screen.attack_requested.connect(self._on_attack)
        self.game_screen.ships_placed.connect(self._on_ships_placed)
        self.game_screen.player_ready.connect(self._on_player_ready)
        self.stacked.addWidget(self.game_screen)

        self.end_screen = EndScreen()
        self.end_screen.play_again_requested.connect(self._on_play_again)
        self.end_screen.main_menu_requested.connect(self._on_main_menu)
        self.end_screen.quit_requested.connect(self._on_quit)
        self.stacked.addWidget(self.end_screen)

        self.stacked.setCurrentIndex(self.SCREEN_START)

        # Kayıt bilgisi
        self._pending_name = ""

    # ─── Bağlantı ───

    def _on_connect_request(self, name: str, host: str, port: int):
        """Bağlantı isteği."""
        self._pending_name = name
        self.game_state.player_name = name
        self.start_screen.set_status("⏳ Bağlanılıyor...")
        self.network.connect_to_server(host, port)

    def _on_connected(self):
        """Sunucuya bağlandı."""
        self.start_screen.set_status("✅ Bağlandı! Rakip bekleniyor...")
        # Hello mesajı gönder
        self.network.send_message(
            create_client_hello(self._pending_name)
        )

    def _on_disconnected(self):
        """Bağlantı koptu."""
        if self.stacked.currentIndex() == self.SCREEN_GAME:
            self.game_screen.set_status("❌ Sunucu bağlantısı koptu!")
            self.game_screen.game_log.add_log("❌ Sunucu bağlantısı koptu!")
        elif self.stacked.currentIndex() == self.SCREEN_START:
            self.start_screen.set_status("❌ Bağlantı koptu.", error=True)

    def _on_connection_error(self, error: str):
        """Bağlantı hatası."""
        self.start_screen.set_status(f"❌ {error}", error=True)

    # ─── Mesaj İşleme ───

    def _on_message(self, msg: dict):
        """Sunucudan gelen mesajı işle."""
        msg_type = msg.get("type")

        if msg_type == MSG_PLAYER_ASSIGNED:
            self._handle_player_assigned(msg)
        elif msg_type == MSG_OPPONENT_JOINED:
            self._handle_opponent_joined(msg)
        elif msg_type == MSG_WAITING:
            self._handle_waiting(msg)
        elif msg_type == MSG_OPPONENT_READY:
            self._handle_opponent_ready()
        elif msg_type == MSG_GAME_START:
            self._handle_game_start(msg)
        elif msg_type == MSG_ATTACK_RESULT:
            self._handle_attack_result(msg)
        elif msg_type == MSG_GAME_OVER:
            self._handle_game_over(msg)
        elif msg_type == MSG_OPPONENT_DISCONNECTED:
            self._handle_opponent_disconnected()
        elif msg_type == MSG_RESET_GAME:
            self._handle_reset_game()
        elif msg_type == MSG_ERROR:
            self._handle_error(msg)

    def _handle_player_assigned(self, msg: dict):
        """Oyuncu ID atandı."""
        self.game_state.player_id = msg.get("player_id")
        name = msg.get("name", "")
        if name:
            self.game_state.player_name = name
        self.setWindowTitle(
            f"⚓ Amiral Battı - {self.game_state.player_name} "
            f"(Oyuncu {self.game_state.player_id})"
        )

    def _handle_opponent_joined(self, msg: dict):
        """Rakip katıldı."""
        opp_name = msg.get("opponent_name", "Rakip")
        self.game_state.opponent_name = opp_name
        self.start_screen.set_status(
            f"✅ Rakip bulundu: {opp_name}. Gemilerini yerleştir!"
        )
        # Oyun ekranına geç
        self.stacked.setCurrentIndex(self.SCREEN_GAME)
        self.game_screen.my_board.set_all_clickable(True)

    def _handle_waiting(self, msg: dict):
        """Bekleme durumu."""
        message = msg.get("message", "Bekleniyor...")
        if self.stacked.currentIndex() == self.SCREEN_START:
            self.start_screen.set_status(f"⏳ {message}")
        elif self.stacked.currentIndex() == self.SCREEN_GAME:
            self.game_screen.game_log.add_log(f"⏳ {message}")

    def _handle_opponent_ready(self):
        """Rakip hazır oldu."""
        if self.stacked.currentIndex() == self.SCREEN_GAME:
            self.game_screen.game_log.add_log(
                "✅ Rakip gemilerini yerleştirdi ve hazır!"
            )

    def _handle_game_start(self, msg: dict):
        """Oyun başladı."""
        my_turn = msg.get("your_turn", False)
        self.game_screen.start_game(my_turn)

    def _handle_attack_result(self, msg: dict):
        """Saldırı sonucu."""
        attacker_id = msg.get("attacker_id")
        row = msg.get("row")
        col = msg.get("col")
        result = msg.get("result")
        sunk_ship = msg.get("sunk_ship")
        next_turn = msg.get("next_turn")

        # Oyun durumunu güncelle
        self.game_state.apply_attack_result(
            attacker_id, row, col, result, sunk_ship,
        )

        # UI güncelle
        self.game_screen.update_after_attack(
            attacker_id, row, col, result, sunk_ship, next_turn,
        )

    def _handle_game_over(self, msg: dict):
        """Oyun bitti."""
        winner_id = msg.get("winner_id")
        self.game_state.game_over = True
        won = (winner_id == self.game_state.player_id)
        self.end_screen.show_result(won)
        self.stacked.setCurrentIndex(self.SCREEN_END)

    def _handle_opponent_disconnected(self):
        """Rakip bağlantısı koptu."""
        if self.stacked.currentIndex() == self.SCREEN_GAME:
            self.game_screen.set_status("❌ Rakip oyundan ayrıldı!")
            self.game_screen.game_log.add_log("❌ Rakip bağlantısı koptu.")
            self.game_screen.opponent_board.set_all_clickable(False)
        elif self.stacked.currentIndex() == self.SCREEN_END:
            pass  # Zaten bitiş ekranında

    def _handle_reset_game(self):
        """Oyun sıfırlandı (tekrar oynama)."""
        self.game_state.reset()
        self.game_screen.enable_placement()
        self.stacked.setCurrentIndex(self.SCREEN_GAME)

    def _handle_error(self, msg: dict):
        """Hata mesajı."""
        error_text = msg.get("message", "Bilinmeyen hata")
        if self.stacked.currentIndex() == self.SCREEN_GAME:
            self.game_screen.game_log.add_log(f"⚠️ Hata: {error_text}")

    # ─── Kullanıcı Eylemleri ───

    def _on_ships_placed(self, ships: list):
        """Gemiler yerleştirildi, sunucuya gönder."""
        self.network.send_message(create_place_ships(ships))

    def _on_player_ready(self):
        """Oyuncu hazır, sunucuya bildir."""
        self.network.send_message(create_player_ready())

    def _on_attack(self, row: int, col: int):
        """Saldırı talebi."""
        self.network.send_message(create_attack(row, col))

    def _on_play_again(self):
        """Tekrar oyna talebi."""
        self.network.send_message(create_play_again_request())
        self.game_screen.game_log.add_log(
            "🔄 Tekrar oynama talebi gönderildi..."
        )

    def _on_main_menu(self):
        """Ana menüye dön."""
        self.network.disconnect()
        self.game_state = GameState()
        self.game_screen.game_state = self.game_state

        self.start_screen.reset()
        self.stacked.setCurrentIndex(self.SCREEN_START)

    def _on_quit(self):
        """Çıkış."""
        self.network.disconnect()
        QApplication.quit()

    def closeEvent(self, event):
        """Pencere kapatıldığında."""
        self.network.disconnect()
        event.accept()


def main():
    """İstemci uygulamasını başlat."""
    app = QApplication(sys.argv)

    # Uygulama geneli font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
