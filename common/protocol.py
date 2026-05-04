"""
Amiral Battı - JSON Mesaj Protokolü
Sunucu ve istemci arasındaki tüm mesaj tiplerini ve
yardımcı fonksiyonları tanımlar.
"""

import json
from common.constants import ENCODING, MESSAGE_DELIMITER

# ─── Mesaj Tipleri ───

# İstemciden sunucuya
MSG_CLIENT_HELLO = "CLIENT_HELLO"
MSG_PLACE_SHIPS = "PLACE_SHIPS"
MSG_PLAYER_READY = "PLAYER_READY"
MSG_ATTACK = "ATTACK"
MSG_PLAY_AGAIN_REQUEST = "PLAY_AGAIN_REQUEST"
MSG_CHAT = "CHAT"

# Sunucudan istemciye
MSG_PLAYER_ASSIGNED = "PLAYER_ASSIGNED"
MSG_OPPONENT_JOINED = "OPPONENT_JOINED"
MSG_GAME_START = "GAME_START"
MSG_ATTACK_RESULT = "ATTACK_RESULT"
MSG_GAME_OVER = "GAME_OVER"
MSG_OPPONENT_DISCONNECTED = "OPPONENT_DISCONNECTED"
MSG_RESET_GAME = "RESET_GAME"
MSG_WAITING = "WAITING"
MSG_ERROR = "ERROR"
MSG_OPPONENT_READY = "OPPONENT_READY"
MSG_PLAY_AGAIN_RESPONSE = "PLAY_AGAIN_RESPONSE"


# ─── Mesaj Oluşturma Fonksiyonları ───

def create_client_hello(name: str) -> dict:
    """İstemci tanıtım mesajı."""
    return {"type": MSG_CLIENT_HELLO, "name": name}


def create_place_ships(ships: list) -> dict:
    """
    Gemi yerleştirme mesajı.
    ships: [{"id": "A1", "name": "Amiral", "cells": [[r,c], ...]}, ...]
    """
    return {"type": MSG_PLACE_SHIPS, "ships": ships}


def create_player_ready() -> dict:
    """Oyuncu hazır mesajı."""
    return {"type": MSG_PLAYER_READY}


def create_attack(row: int, col: int) -> dict:
    """Saldırı mesajı."""
    return {"type": MSG_ATTACK, "row": row, "col": col}


def create_play_again_request() -> dict:
    """Tekrar oynama talebi."""
    return {"type": MSG_PLAY_AGAIN_REQUEST}


def create_player_assigned(player_id: int, name: str) -> dict:
    """Oyuncuya ID atama mesajı."""
    return {
        "type": MSG_PLAYER_ASSIGNED,
        "player_id": player_id,
        "name": name,
    }


def create_opponent_joined(opponent_name: str) -> dict:
    """Rakibin katıldığı bilgisi."""
    return {"type": MSG_OPPONENT_JOINED, "opponent_name": opponent_name}


def create_game_start(your_turn: bool) -> dict:
    """Oyun başlangıç mesajı."""
    return {"type": MSG_GAME_START, "your_turn": your_turn}


def create_attack_result(
    attacker_id: int,
    row: int,
    col: int,
    result: str,
    sunk_ship: str | None,
    next_turn: int,
) -> dict:
    """Saldırı sonucu mesajı."""
    return {
        "type": MSG_ATTACK_RESULT,
        "attacker_id": attacker_id,
        "row": row,
        "col": col,
        "result": result,
        "sunk_ship": sunk_ship,
        "next_turn": next_turn,
    }


def create_game_over(winner_id: int) -> dict:
    """Oyun sonu mesajı."""
    return {"type": MSG_GAME_OVER, "winner_id": winner_id}


def create_opponent_disconnected() -> dict:
    """Rakip bağlantı kopması mesajı."""
    return {"type": MSG_OPPONENT_DISCONNECTED}


def create_reset_game() -> dict:
    """Oyun sıfırlama mesajı."""
    return {"type": MSG_RESET_GAME}


def create_waiting(message: str) -> dict:
    """Bekleme durumu mesajı."""
    return {"type": MSG_WAITING, "message": message}


def create_error(message: str) -> dict:
    """Hata mesajı."""
    return {"type": MSG_ERROR, "message": message}


def create_opponent_ready() -> dict:
    """Rakip hazır bilgisi."""
    return {"type": MSG_OPPONENT_READY}


def create_play_again_response(accepted: bool) -> dict:
    """Tekrar oynama yanıtı."""
    return {"type": MSG_PLAY_AGAIN_RESPONSE, "accepted": accepted}


# ─── Serileştirme / Ayrıştırma ───

def encode_message(msg: dict) -> bytes:
    """
    Bir dict mesajı JSON stringe çevirip newline ekleyerek
    bytes olarak döndürür.
    """
    text = json.dumps(msg, ensure_ascii=False) + MESSAGE_DELIMITER
    return text.encode(ENCODING)


def decode_messages(data: str) -> list:
    """
    Gelen ham veriyi satır satır ayırıp JSON nesnelerine çevirir.
    Ayrıştırılamayan satırlar atlanır.
    """
    messages = []
    lines = data.split(MESSAGE_DELIMITER)
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        try:
            msg = json.loads(stripped)
            messages.append(msg)
        except json.JSONDecodeError:
            continue
    return messages
