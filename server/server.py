"""
Amiral Battı - Sunucu (Konsol Uygulaması)
İki oyuncuyu eşleştirir, oyun mantığını yönetir ve
istemciler arası iletişimi koordine eder.

Kullanım:
    python server/server.py --host 0.0.0.0 --port 5000
"""

import sys
import os
import socket
import threading
import argparse
import logging
import time

# Proje kökünü Python path'ine ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.constants import (
    DEFAULT_HOST, DEFAULT_PORT, BUFFER_SIZE, ENCODING,
    BOARD_SIZE, RESULT_MISS, RESULT_HIT, RESULT_SUNK,
    CELL_EMPTY, CELL_SHIP, CELL_HIT, CELL_MISS, CELL_SUNK,
    TOTAL_SHIP_CELLS,
)
from common.protocol import (
    encode_message, decode_messages,
    create_player_assigned, create_opponent_joined,
    create_game_start, create_attack_result,
    create_game_over, create_opponent_disconnected,
    create_waiting, create_error, create_reset_game,
    create_opponent_ready,
    MSG_CLIENT_HELLO, MSG_PLACE_SHIPS, MSG_PLAYER_READY,
    MSG_ATTACK, MSG_PLAY_AGAIN_REQUEST,
)

# ─── Loglama Ayarları ───
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)-8s %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("AmiralBattiSunucu")


class PlayerConnection:
    """Tek bir oyuncu bağlantısını temsil eder."""

    def __init__(self, conn: socket.socket, addr: tuple, player_id: int):
        self.conn = conn
        self.addr = addr
        self.player_id = player_id
        self.name = f"Oyuncu{player_id}"
        self.board = [[CELL_EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.ships = []          # Gemi verisi (dict listesi)
        self.is_ready = False
        self.hits_taken = 0      # Bu oyuncuya yapılan isabetli atış sayısı
        self.attacked_cells = set()  # Bu oyuncuya atış yapılmış kareler
        self.buffer = ""         # Alınan veri tamponu
        self.play_again = False  # Tekrar oynama talebi

    def send(self, msg: dict):
        """Oyuncuya mesaj gönder."""
        try:
            self.conn.sendall(encode_message(msg))
        except (OSError, ConnectionError) as exc:
            logger.warning("Mesaj gönderilemedi → %s: %s", self.name, exc)

    def reset_game_state(self):
        """Oyun durumunu sıfırla (bağlantıyı koruyarak)."""
        self.board = [[CELL_EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.ships = []
        self.is_ready = False
        self.hits_taken = 0
        self.attacked_cells = set()
        self.play_again = False


class GameRoom:
    """İki oyuncu arasındaki bir oyun odasını yönetir."""

    def __init__(self, room_id: int):
        self.room_id = room_id
        self.players: dict[int, PlayerConnection] = {}
        self.current_turn = 1  # Sıra kimde (player_id)
        self.game_started = False
        self.game_over = False
        self.lock = threading.Lock()

    def add_player(self, player: PlayerConnection):
        """Odaya oyuncu ekle."""
        self.players[player.player_id] = player

    def get_opponent(self, player_id: int) -> PlayerConnection | None:
        """Verilen oyuncunun rakibini döndür."""
        opp_id = 2 if player_id == 1 else 1
        return self.players.get(opp_id)

    def both_ready(self) -> bool:
        """İki oyuncu da hazır mı?"""
        return all(p.is_ready for p in self.players.values())

    def place_ships_on_board(self, player: PlayerConnection, ships: list):
        """
        Oyuncunun gemilerini tahtasına yerleştirir.
        Doğrulama yaparak geçersiz yerleştirmeleri reddeder.
        """
        # Tahtayı sıfırla
        player.board = [[CELL_EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        player.ships = ships

        for ship in ships:
            for cell in ship["cells"]:
                r, c = cell[0], cell[1]
                if not (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE):
                    return False, "Gemi tahta dışına taşıyor."
                if player.board[r][c] != CELL_EMPTY:
                    return False, "Gemiler üst üste gelemez."
                player.board[r][c] = CELL_SHIP

        return True, "OK"

    def process_attack(self, attacker_id: int, row: int, col: int):
        """
        Saldırıyı işle. Sonuç olarak (result, sunk_ship, game_over) döndür.
        """
        defender = self.get_opponent(attacker_id)
        if defender is None:
            return None, None, False

        # Aynı kareye tekrar atış kontrolü
        if (row, col) in defender.attacked_cells:
            return None, None, False

        defender.attacked_cells.add((row, col))

        cell_value = defender.board[row][col]

        if cell_value == CELL_SHIP:
            # İsabet!
            defender.board[row][col] = CELL_HIT
            defender.hits_taken += 1

            # Gemi battı mı kontrol et
            sunk_ship_name = self._check_sunk(defender, row, col)

            if sunk_ship_name:
                result = RESULT_SUNK
            else:
                result = RESULT_HIT
                sunk_ship_name = None

            # Oyun bitti mi?
            is_game_over = defender.hits_taken >= TOTAL_SHIP_CELLS
            return result, sunk_ship_name, is_game_over
        else:
            # Iskalama
            defender.board[row][col] = CELL_MISS
            return RESULT_MISS, None, False

    def _check_sunk(self, defender: PlayerConnection, row: int, col: int) -> str | None:
        """
        Verilen koordinattaki vurulan gemi tamamen battı mı kontrol eder.
        Battıysa gemi adını döndürür, batmadıysa None.
        """
        for ship in defender.ships:
            cells = ship["cells"]
            if [row, col] in cells:
                # Bu geminin tüm hücreleri vuruldu mu?
                all_hit = all(
                    defender.board[c[0]][c[1]] == CELL_HIT
                    for c in cells
                )
                if all_hit:
                    # Batmış olarak işaretle
                    for c in cells:
                        defender.board[c[0]][c[1]] = CELL_SUNK
                    return ship["name"]
        return None

    def reset(self):
        """Odayı yeniden başlat."""
        for player in self.players.values():
            player.reset_game_state()
        self.current_turn = 1
        self.game_started = False
        self.game_over = False


class BattleshipServer:
    """Ana sunucu sınıfı. Bağlantıları kabul eder, odalar oluşturur."""

    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.server_socket = None
        self.rooms: dict[int, GameRoom] = {}
        self.room_counter = 0
        self.waiting_player: PlayerConnection | None = None
        self.waiting_lock = threading.Lock()
        self.running = False

    @staticmethod
    def _is_ipv6_host(host: str) -> bool:
        """Host metnine göre IPv6 dinleme gerekip gerekmediğini belirle."""
        return ":" in host

    def _create_server_socket(self) -> tuple[socket.socket, str]:
        """Host tipine uygun TCP socket oluştur ve dual-stack ayarını yap."""
        family = socket.AF_INET6 if self._is_ipv6_host(self.host) else socket.AF_INET
        protocol_label = "IPv6 Dual Stack" if family == socket.AF_INET6 else "IPv4"

        try:
            address_info = socket.getaddrinfo(
                self.host,
                self.port,
                family,
                socket.SOCK_STREAM,
                0,
                socket.AI_PASSIVE,
            )[0]
        except socket.gaierror as exc:
            raise OSError(f"Adres çözümlenemedi ({self.host}:{self.port}): {exc}") from exc

        server_socket = socket.socket(address_info[0], address_info[1], address_info[2])
        try:
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

            if family == socket.AF_INET6:
                try:
                    server_socket.setsockopt(
                        socket.IPPROTO_IPV6,
                        socket.IPV6_V6ONLY,
                        0,
                    )
                except (AttributeError, OSError) as exc:
                    raise OSError(
                        "IPv6 dual-stack etkinleştirilemedi "
                        f"(IPV6_V6ONLY=0): {exc}"
                    ) from exc

            server_socket.bind(address_info[4])
            server_socket.listen(5)
        except OSError:
            server_socket.close()
            raise

        return server_socket, protocol_label

    def _format_bind_address(self) -> str:
        """Loglarda IPv6 adresini köşeli parantezle göster."""
        if self._is_ipv6_host(self.host):
            return f"[{self.host}]:{self.port}"
        return f"{self.host}:{self.port}"

    def start(self):
        """Sunucuyu başlat."""
        try:
            self.server_socket, protocol_label = self._create_server_socket()
        except OSError as exc:
            logger.error("Sunucu başlatılamadı: %s", exc)
            self.shutdown()
            raise SystemExit(1) from exc

        self.running = True

        logger.info("=" * 60)
        logger.info("  AMİRAL BATTI SUNUCUSU")
        logger.info("  Adres : %s", self._format_bind_address())
        logger.info("  Protokol : %s", protocol_label)
        logger.info("  Durum : Bağlantı bekleniyor...")
        logger.info("=" * 60)

        try:
            while self.running:
                try:
                    conn, addr = self.server_socket.accept()
                    logger.info("Yeni bağlantı: %s:%d", addr[0], addr[1])
                    thread = threading.Thread(
                        target=self._handle_new_connection,
                        args=(conn, addr),
                        daemon=True,
                    )
                    thread.start()
                except OSError:
                    break
        except KeyboardInterrupt:
            logger.info("Sunucu kapatılıyor...")
        finally:
            self.shutdown()

    def shutdown(self):
        """Sunucuyu kapat."""
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except OSError:
                pass
        logger.info("Sunucu kapatıldı.")

    def _handle_new_connection(self, conn: socket.socket, addr: tuple):
        """Yeni bir bağlantıyı eşleştir."""
        with self.waiting_lock:
            if self.waiting_player is None:
                # Birinci oyuncu - bekle
                player = PlayerConnection(conn, addr, player_id=1)
                self.waiting_player = player
                logger.info("Oyuncu 1 bağlandı: %s:%d - Rakip bekleniyor...", addr[0], addr[1])
                player.send(create_waiting("Rakip bekleniyor..."))
            else:
                # İkinci oyuncu - oda oluştur
                player1 = self.waiting_player
                self.waiting_player = None

                player2 = PlayerConnection(conn, addr, player_id=2)

                self.room_counter += 1
                room = GameRoom(self.room_counter)
                room.add_player(player1)
                room.add_player(player2)
                self.rooms[self.room_counter] = room

                logger.info(
                    "Oda #%d oluşturuldu: %s vs %s",
                    room.room_id,
                    f"{player1.addr[0]}:{player1.addr[1]}",
                    f"{player2.addr[0]}:{player2.addr[1]}",
                )

                # Her iki oyuncu için dinleyici thread başlat
                t1 = threading.Thread(
                    target=self._player_listener,
                    args=(room, player1),
                    daemon=True,
                )
                t2 = threading.Thread(
                    target=self._player_listener,
                    args=(room, player2),
                    daemon=True,
                )
                t1.start()
                t2.start()

    def _player_listener(self, room: GameRoom, player: PlayerConnection):
        """Bir oyuncudan gelen mesajları dinle ve işle."""
        try:
            while self.running:
                try:
                    data = player.conn.recv(BUFFER_SIZE)
                except (ConnectionResetError, ConnectionAbortedError, OSError):
                    data = None

                if not data:
                    logger.info(
                        "Oda #%d - %s bağlantısı koptu.",
                        room.room_id, player.name,
                    )
                    self._handle_disconnect(room, player)
                    return

                player.buffer += data.decode(ENCODING)
                messages = decode_messages(player.buffer)

                # Tamamlanmamış mesajı tamponda bırak
                if not player.buffer.endswith("\n"):
                    last_newline = player.buffer.rfind("\n")
                    if last_newline >= 0:
                        player.buffer = player.buffer[last_newline + 1:]
                    # else: henüz tam mesaj gelmemiş, tamponu koru
                else:
                    player.buffer = ""

                for msg in messages:
                    self._process_message(room, player, msg)

        except Exception as exc:
            logger.error(
                "Oda #%d - %s hata: %s",
                room.room_id, player.name, exc,
            )
            self._handle_disconnect(room, player)

    def _process_message(self, room: GameRoom, player: PlayerConnection, msg: dict):
        """Gelen mesajı türüne göre işle."""
        msg_type = msg.get("type")

        if msg_type == MSG_CLIENT_HELLO:
            self._handle_hello(room, player, msg)

        elif msg_type == MSG_PLACE_SHIPS:
            self._handle_place_ships(room, player, msg)

        elif msg_type == MSG_PLAYER_READY:
            self._handle_player_ready(room, player)

        elif msg_type == MSG_ATTACK:
            self._handle_attack(room, player, msg)

        elif msg_type == MSG_PLAY_AGAIN_REQUEST:
            self._handle_play_again(room, player)

        else:
            logger.warning(
                "Oda #%d - %s bilinmeyen mesaj tipi: %s",
                room.room_id, player.name, msg_type,
            )

    def _handle_hello(self, room: GameRoom, player: PlayerConnection, msg: dict):
        """CLIENT_HELLO mesajını işle."""
        player.name = msg.get("name", f"Oyuncu{player.player_id}")
        logger.info(
            "Oda #%d - %s (ID:%d) tanıtıldı.",
            room.room_id, player.name, player.player_id,
        )
        # Oyuncuya ID ata
        player.send(create_player_assigned(player.player_id, player.name))

        # Rakibin adını bildir
        opponent = room.get_opponent(player.player_id)
        if opponent and opponent.name:
            player.send(create_opponent_joined(opponent.name))
            opponent.send(create_opponent_joined(player.name))

    def _handle_place_ships(self, room: GameRoom, player: PlayerConnection, msg: dict):
        """PLACE_SHIPS mesajını işle."""
        ships = msg.get("ships", [])

        with room.lock:
            success, error_msg = room.place_ships_on_board(player, ships)

        if success:
            logger.info(
                "Oda #%d - %s gemilerini yerleştirdi.",
                room.room_id, player.name,
            )
        else:
            logger.warning(
                "Oda #%d - %s gemi yerleştirme hatası: %s",
                room.room_id, player.name, error_msg,
            )
            player.send(create_error(error_msg))

    def _handle_player_ready(self, room: GameRoom, player: PlayerConnection):
        """PLAYER_READY mesajını işle."""
        with room.lock:
            player.is_ready = True
            logger.info(
                "Oda #%d - %s hazır!",
                room.room_id, player.name,
            )

            # Rakibe bildir
            opponent = room.get_opponent(player.player_id)
            if opponent:
                opponent.send(create_opponent_ready())

            # İki oyuncu da hazırsa oyunu başlat
            if room.both_ready() and not room.game_started:
                room.game_started = True
                room.current_turn = 1  # Oyuncu 1 başlar

                logger.info("Oda #%d - OYUN BAŞLIYOR!", room.room_id)

                for pid, p in room.players.items():
                    p.send(create_game_start(your_turn=(pid == room.current_turn)))

    def _handle_attack(self, room: GameRoom, player: PlayerConnection, msg: dict):
        """ATTACK mesajını işle."""
        with room.lock:
            # Sıra kontrolü
            if room.game_over:
                player.send(create_error("Oyun bitti."))
                return

            if room.current_turn != player.player_id:
                player.send(create_error("Sıra sende değil!"))
                return

            row = msg.get("row")
            col = msg.get("col")

            if row is None or col is None:
                player.send(create_error("Geçersiz koordinat."))
                return

            if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
                player.send(create_error("Koordinat tahta dışında."))
                return

            # Rakibin tahtasında aynı kareye daha önce atış yapılmış mı?
            defender = room.get_opponent(player.player_id)
            if defender and (row, col) in defender.attacked_cells:
                player.send(create_error("Bu kareye zaten atış yaptın!"))
                return

            result, sunk_ship, is_game_over = room.process_attack(
                player.player_id, row, col,
            )

            if result is None:
                player.send(create_error("Atış işlenemedi."))
                return

            # Sırayı değiştir
            next_turn = (
                player.player_id
                if result in (RESULT_HIT, RESULT_SUNK)
                else (2 if player.player_id == 1 else 1)
            )
            room.current_turn = next_turn

            from common.constants import COLUMN_LABELS
            cell_label = f"{COLUMN_LABELS[col]}{row + 1}"

            result_text = {"miss": "Iska", "hit": "İsabet", "sunk": "Battı"}
            logger.info(
                "Oda #%d - %s → %s: %s%s",
                room.room_id, player.name, cell_label,
                result_text.get(result, result),
                f" ({sunk_ship})" if sunk_ship else "",
            )

            # Sonucu her iki oyuncuya da gönder
            result_msg = create_attack_result(
                attacker_id=player.player_id,
                row=row,
                col=col,
                result=result,
                sunk_ship=sunk_ship,
                next_turn=next_turn,
            )

            for p in room.players.values():
                p.send(result_msg)

            # Oyun bitti mi?
            if is_game_over:
                room.game_over = True
                logger.info(
                    "Oda #%d - OYUN BİTTİ! Kazanan: %s",
                    room.room_id, player.name,
                )
                game_over_msg = create_game_over(winner_id=player.player_id)
                for p in room.players.values():
                    p.send(game_over_msg)

    def _handle_play_again(self, room: GameRoom, player: PlayerConnection):
        """PLAY_AGAIN_REQUEST mesajını işle."""
        with room.lock:
            player.play_again = True
            logger.info(
                "Oda #%d - %s tekrar oynamak istiyor.",
                room.room_id, player.name,
            )

            # İki oyuncu da istiyorsa oyunu sıfırla
            all_want = all(p.play_again for p in room.players.values())

            if all_want:
                room.reset()
                logger.info("Oda #%d - Oyun sıfırlandı!", room.room_id)
                for p in room.players.values():
                    p.send(create_reset_game())
            else:
                opponent = room.get_opponent(player.player_id)
                if opponent:
                    opponent.send(create_waiting(
                        f"{player.name} tekrar oynamak istiyor. Kabul ediyor musun?"
                    ))

    def _handle_disconnect(self, room: GameRoom, player: PlayerConnection):
        """Oyuncu bağlantı kopması."""
        try:
            player.conn.close()
        except OSError:
            pass

        opponent = room.get_opponent(player.player_id)
        if opponent:
            opponent.send(create_opponent_disconnected())
            logger.info(
                "Oda #%d - %s'e rakibin koptuğu bildirildi.",
                room.room_id, opponent.name,
            )


def main():
    """Sunucuyu komut satırı argümanlarıyla başlat."""
    parser = argparse.ArgumentParser(
        description="Amiral Battı - Sunucu",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Örnekler:
  python server/server.py
  python server/server.py --port 8080
  python server/server.py --host 0.0.0.0 --port 5000
  python server/server.py --host :: --port 5050
        """,
    )
    parser.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help=f"Dinlenecek adres (varsayılan: {DEFAULT_HOST})",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Dinlenecek port (varsayılan: {DEFAULT_PORT})",
    )
    args = parser.parse_args()

    server = BattleshipServer(args.host, args.port)
    server.start()


if __name__ == "__main__":
    main()
