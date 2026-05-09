"""
Amiral Battı - Ağ Modülü (İstemci)
Sunucuya TCP bağlantısı kurar, mesaj gönderir/alır.
Qt sinyalleri aracılığıyla UI ile haberleşir.
"""

import socket
import threading

from PyQt5.QtCore import QObject, pyqtSignal

from common.constants import BUFFER_SIZE, ENCODING
from common.protocol import encode_message, decode_messages


class NetworkClient(QObject):
    """
    Sunucu ile ağ iletişimini yöneten istemci sınıfı.
    Gelen mesajlar Qt sinyalleri ile UI katmanına aktarılır.
    """

    # ─── Sinyaller ───
    message_received = pyqtSignal(dict)      # Sunucudan gelen her mesaj
    connected = pyqtSignal()                  # Bağlantı kuruldu
    disconnected = pyqtSignal()               # Bağlantı koptu
    connection_error = pyqtSignal(str)        # Bağlantı hatası

    def __init__(self, parent=None):
        super().__init__(parent)
        self._socket: socket.socket | None = None
        self._listener_thread: threading.Thread | None = None
        self._running = False
        self._buffer = ""
        self._lock = threading.Lock()

    @property
    def is_connected(self) -> bool:
        """Bağlantı durumunu döndür."""
        return self._running and self._socket is not None

    def connect_to_server(self, host: str, port: int):
        """
        Sunucuya bağlan. Bağlantı ayrı bir thread'de kurulur
        böylece UI donmaz.
        """
        thread = threading.Thread(
            target=self._connect_worker,
            args=(host, port),
            daemon=True,
        )
        thread.start()

    @staticmethod
    def _normalize_host(host: str) -> str:
        """IPv6 adresi köşeli parantezle girilirse bağlantı için sadeleştir."""
        host = host.strip()
        if host.startswith("[") and host.endswith("]"):
            return host[1:-1]
        return host

    def _open_socket(self, host: str, port: int) -> socket.socket:
        """IPv4/IPv6 uyumlu adres çözümleme ile TCP bağlantısı kur."""
        normalized_host = self._normalize_host(host)

        try:
            address_infos = socket.getaddrinfo(
                normalized_host,
                port,
                socket.AF_UNSPEC,
                socket.SOCK_STREAM,
            )
        except socket.gaierror as exc:
            raise OSError(f"Sunucu adresi çözümlenemedi: {exc}") from exc

        last_error: OSError | None = None
        for family, socktype, proto, _, sockaddr in address_infos:
            sock = socket.socket(family, socktype, proto)
            sock.settimeout(10)
            try:
                sock.connect(sockaddr)
                sock.settimeout(None)
                return sock
            except OSError as exc:
                last_error = exc
                sock.close()

        if last_error:
            raise last_error
        raise OSError("Sunucu için uygun IPv4/IPv6 adresi bulunamadı.")

    def _connect_worker(self, host: str, port: int):
        """Bağlantı kurma işçi thread'i."""
        try:
            sock = self._open_socket(host, port)

            with self._lock:
                self._socket = sock
                self._running = True
                self._buffer = ""

            self.connected.emit()

            # Dinleyici thread'i başlat
            self._listener_thread = threading.Thread(
                target=self._listen_loop,
                daemon=True,
            )
            self._listener_thread.start()

        except (ConnectionRefusedError, TimeoutError) as exc:
            self.connection_error.emit(
                f"Sunucuya bağlanılamadı: {exc}"
            )
        except OSError as exc:
            self.connection_error.emit(
                f"Ağ hatası: {exc}"
            )

    def _listen_loop(self):
        """Sunucudan gelen mesajları sürekli dinle."""
        try:
            while self._running:
                try:
                    data = self._socket.recv(BUFFER_SIZE)
                except (ConnectionResetError, ConnectionAbortedError, OSError):
                    data = None

                if not data:
                    self._running = False
                    self.disconnected.emit()
                    return

                self._buffer += data.decode(ENCODING)

                # Tam mesajları ayıkla
                while "\n" in self._buffer:
                    line, self._buffer = self._buffer.split("\n", 1)
                    line = line.strip()
                    if line:
                        messages = decode_messages(line)
                        for msg in messages:
                            self.message_received.emit(msg)

        except Exception:
            self._running = False
            self.disconnected.emit()

    def send_message(self, msg: dict):
        """Sunucuya mesaj gönder."""
        with self._lock:
            if self._socket and self._running:
                try:
                    self._socket.sendall(encode_message(msg))
                except (OSError, ConnectionError):
                    self._running = False
                    self.disconnected.emit()

    def disconnect(self):
        """Bağlantıyı kapat."""
        self._running = False
        with self._lock:
            if self._socket:
                try:
                    self._socket.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                try:
                    self._socket.close()
                except OSError:
                    pass
                self._socket = None
