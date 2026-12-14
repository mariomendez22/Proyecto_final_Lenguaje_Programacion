"""Servidor TCP que difunde notificaciones JSON a los clientes conectados.

Protocolo: una notificación JSON por línea (UTF-8 terminada en \n).
Los clientes mantienen abierta la conexión para recibir eventos.
"""
import json
import socket
import socketserver
import threading


class _TCPHandler(socketserver.StreamRequestHandler):
    def setup(self):
        super().setup()
        self.server.register(self.request)
        self.server.send_to(self.request, {"type": "connected", "message": "Conectado al servidor de notificaciones"})

    def handle(self):
        # Mantiene viva la conexión. El cliente puede enviar {"type":"ping"}.
        while True:
            try:
                line = self.rfile.readline()
                if not line:
                    break
                try:
                    message = json.loads(line.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    self.server.send_to(self.request, {"type": "error", "message": "Mensaje JSON inválido"})
                    continue
                if isinstance(message, dict) and message.get("type") == "ping":
                    self.server.send_to(self.request, {"type": "pong"})
            except (ConnectionError, OSError):
                break

    def finish(self):
        self.server.unregister(self.request)
        super().finish()


class _ThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address):
        self.clients = set()
        self.clients_lock = threading.Lock()
        self.write_locks = {}
        super().__init__(address, _TCPHandler)

    def register(self, client):
        with self.clients_lock:
            self.clients.add(client)
            self.write_locks[client] = threading.Lock()

    def unregister(self, client):
        with self.clients_lock:
            self.clients.discard(client)
            self.write_locks.pop(client, None)

    def send_to(self, client, payload):
        data = (json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        with self.clients_lock:
            write_lock = self.write_locks.get(client)
        if write_lock is None:
            return False
        try:
            with write_lock:
                client.sendall(data)
            return True
        except OSError:
            self.unregister(client)
            return False

    def broadcast(self, payload):
        with self.clients_lock:
            clients = list(self.clients)
        sent = 0
        for client in clients:
            if self.send_to(client, payload):
                sent += 1
        return sent


class SocketNotificationServer:
    def __init__(self, host="0.0.0.0", port=8027):
        self.host = host
        self.port = int(port)
        self.server = None
        self.thread = None

    def start(self):
        if self.server is not None:
            return
        self.server = _ThreadingTCPServer((self.host, self.port))
        self.thread = threading.Thread(target=self.server.serve_forever, name="tcp-notifications", daemon=True)
        self.thread.start()

    def broadcast(self, event, entity, action, details=None):
        if self.server is None:
            return 0
        payload = {
            "type": "inventory.changed",
            "event": event,
            "entity": entity,
            "action": action,
            "details": details or {},
        }
        return self.server.broadcast(payload)

    def stop(self):
        if self.server is None:
            return
        self.server.shutdown()
        self.server.server_close()
        self.server = None
        self.thread = None
