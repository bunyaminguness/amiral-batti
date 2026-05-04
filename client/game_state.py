"""
Amiral Battı - Oyun Durumu (İstemci)
Oyuncunun tahta durumu, gemileri ve atış geçmişini tutar.
"""

import random

from common.constants import (
    BOARD_SIZE, SHIP_DEFINITIONS,
    CELL_EMPTY, CELL_SHIP, CELL_MISS, CELL_HIT, CELL_SUNK,
    RESULT_MISS, RESULT_HIT, RESULT_SUNK,
)


class GameState:
    """İstemci tarafındaki oyun durumunu yönetir."""

    def __init__(self):
        self.player_id: int | None = None
        self.player_name: str = ""
        self.opponent_name: str = ""
        self.is_my_turn: bool = False
        self.game_started: bool = False
        self.game_over: bool = False

        # Kendi tahtam: gemilerim ve rakibin bana yaptığı atışlar
        self.my_board = [[CELL_EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]

        # Rakip tahtası: benim yaptığım atışların sonuçları
        self.opponent_board = [[CELL_EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]

        # Yerleştirilen gemiler (dict listesi)
        self.placed_ships: list[dict] = []

        # Yerleştirme sırasında kullanılan geçici tahta
        self.placement_board = [[CELL_EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]

    def reset(self):
        """Oyun durumunu sıfırla (yeniden oynama için)."""
        self.is_my_turn = False
        self.game_started = False
        self.game_over = False
        self.my_board = [[CELL_EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.opponent_board = [[CELL_EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.placed_ships = []
        self.placement_board = [[CELL_EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]

    # ─── Gemi Yerleştirme ───

    def can_place_ship(self, row: int, col: int, size: int, horizontal: bool) -> bool:
        """Geminin verilen konuma yerleştirilebilir olup olmadığını kontrol eder."""
        cells = self._get_ship_cells(row, col, size, horizontal)
        if cells is None:
            return False
        for r, c in cells:
            if self.placement_board[r][c] != CELL_EMPTY:
                return False
        return True

    def place_ship(
        self, ship_id: str, ship_name: str, row: int, col: int,
        size: int, horizontal: bool,
    ) -> bool:
        """
        Gemiyi yerleştir. Başarılıysa True döndürür.
        """
        cells = self._get_ship_cells(row, col, size, horizontal)
        if cells is None:
            return False

        for r, c in cells:
            if self.placement_board[r][c] != CELL_EMPTY:
                return False

        # Yerleştir
        for r, c in cells:
            self.placement_board[r][c] = CELL_SHIP

        ship_data = {
            "id": ship_id,
            "name": ship_name,
            "cells": [[r, c] for r, c in cells],
        }
        self.placed_ships.append(ship_data)
        return True

    def remove_ship(self, ship_id: str) -> bool:
        """Yerleştirilen bir gemiyi kaldır."""
        for i, ship in enumerate(self.placed_ships):
            if ship["id"] == ship_id:
                for cell in ship["cells"]:
                    r, c = cell[0], cell[1]
                    self.placement_board[r][c] = CELL_EMPTY
                self.placed_ships.pop(i)
                return True
        return False

    def clear_placement(self):
        """Tüm yerleştirmeleri temizle."""
        self.placement_board = [[CELL_EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.placed_ships = []

    def random_placement(self):
        """Gemileri rastgele yerleştir."""
        self.clear_placement()

        ship_counter = 0
        for ship_name, size, count in SHIP_DEFINITIONS:
            for idx in range(count):
                ship_counter += 1
                ship_id = f"{ship_name[0]}{ship_counter}"
                placed = False
                attempts = 0
                while not placed and attempts < 1000:
                    row = random.randint(0, BOARD_SIZE - 1)
                    col = random.randint(0, BOARD_SIZE - 1)
                    horizontal = random.choice([True, False])
                    if self.can_place_ship(row, col, size, horizontal):
                        self.place_ship(ship_id, ship_name, row, col, size, horizontal)
                        placed = True
                    attempts += 1

    def finalize_placement(self):
        """Yerleştirmeyi onayla ve kendi tahtama kopyala."""
        self.my_board = [row[:] for row in self.placement_board]

    def get_ships_data(self) -> list:
        """Sunucuya gönderilecek gemi verisini döndür."""
        return self.placed_ships

    def get_expected_ship_count(self) -> int:
        """Beklenen toplam gemi sayısını döndür."""
        return sum(count for _, _, count in SHIP_DEFINITIONS)

    # ─── Saldırı İşleme ───

    def apply_attack_result(self, attacker_id: int, row: int, col: int, result: str, sunk_ship: str | None):
        """
        Saldırı sonucunu ilgili tahtaya uygula.
        attacker_id benim ID'mse → opponent_board güncellenir.
        attacker_id rakipse → my_board güncellenir.
        """
        if attacker_id == self.player_id:
            # Benim atışım → rakip tahtasını güncelle
            if result == RESULT_MISS:
                self.opponent_board[row][col] = CELL_MISS
            elif result == RESULT_HIT:
                self.opponent_board[row][col] = CELL_HIT
            elif result == RESULT_SUNK:
                self.opponent_board[row][col] = CELL_SUNK
        else:
            # Rakibin atışı → kendi tahtamı güncelle
            if result == RESULT_MISS:
                self.my_board[row][col] = CELL_MISS
            elif result == RESULT_HIT:
                self.my_board[row][col] = CELL_HIT
            elif result == RESULT_SUNK:
                self.my_board[row][col] = CELL_SUNK

    def already_attacked(self, row: int, col: int) -> bool:
        """Bu kareye daha önce atış yapıldı mı kontrol et."""
        return self.opponent_board[row][col] != CELL_EMPTY

    # ─── Yardımcı ───

    @staticmethod
    def _get_ship_cells(row: int, col: int, size: int, horizontal: bool):
        """Gemi hücrelerini hesapla. Tahta dışıysa None döndür."""
        cells = []
        for i in range(size):
            r = row if horizontal else row + i
            c = col + i if horizontal else col
            if r < 0 or r >= BOARD_SIZE or c < 0 or c >= BOARD_SIZE:
                return None
            cells.append((r, c))
        return cells
