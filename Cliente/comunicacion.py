"""Cliente TCP persistente para recibir notificaciones de inventario."""
import json
import socket
import threading
from diagnostico_hilos import actualizar as actualizar_diagnostico
from PySide6.QtCore import QThread, Signal

class ClienteNotificaciones(QThread):
    conectado = Signal(str)
    desconectado = Signal(str)
    error = Signal(str)
    evento = Signal(dict)

    def __init__(self, ip="69.48.183.13", puerto=8027, parent=None):
        super().__init__(parent)
        self.ip, self.puerto = ip, int(puerto)
        self._socket = None
        self._detener = False

    def run(self):
        actualizar_diagnostico("tcp", "Activo", threading.get_ident())
        while not self._detener:
            try:
                with socket.create_connection((self.ip, self.puerto), timeout=8) as sock:
                    self._socket = sock
                    sock.settimeout(1)
                    self.conectado.emit("Conectado al servidor de notificaciones")
                    buffer = b""
                    while not self._detener:
                        try:
                            data = sock.recv(4096)
                            if not data:
                                break
                            buffer += data
                            while b"\n" in buffer:
                                line, buffer = buffer.split(b"\n", 1)
                                if not line:
                                    continue
                                try:
                                    payload = json.loads(line.decode("utf-8"))
                                    if payload.get("type") == "inventory.changed":
                                        self.evento.emit(payload)
                                except (UnicodeDecodeError, json.JSONDecodeError):
                                    self.error.emit("Se recibió una notificación inválida")
                        except socket.timeout:
                            continue
                if not self._detener:
                    self.desconectado.emit("Conexión TCP cerrada; reintentando...")
            except OSError as exc:
                if not self._detener:
                    self.error.emit(f"TCP: {exc}; reintentando...")
            self._socket = None
            if not self._detener:
                self.msleep(2500)
        actualizar_diagnostico("tcp", "Detenido", threading.get_ident())

    def detener(self):
        self._detener = True
        actualizar_diagnostico("tcp", "Deteniéndose", threading.get_ident())
        if self._socket:
            try: self._socket.shutdown(socket.SHUT_RDWR)
            except OSError: pass
            try: self._socket.close()
            except OSError: pass
        if self.isRunning():
            self.wait(2500)

def enviar_mensaje(ip, puerto, mensaje):
    payload = {"type": "ping"} if str(mensaje).strip().lower() == "ping" else {"type": "message", "message": str(mensaje)}
    with socket.create_connection((ip, int(puerto)), timeout=5) as sock:
        sock.settimeout(5)
        sock.sendall((json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"))
        return sock.recv(4096).decode("utf-8", errors="replace").strip()
