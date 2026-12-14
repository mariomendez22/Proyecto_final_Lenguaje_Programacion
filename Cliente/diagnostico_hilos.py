"""Registro ligero de actividad para el panel de diagnóstico de hilos."""
import threading
from datetime import datetime

_lock = threading.Lock()
_estados = {
    "autenticacion": {"nombre": "Hilo de autenticación (AuthWorker)", "estado": "Sin ejecutar", "identificador": None, "actualizado": None},
    "tcp": {"nombre": "Hilo de comunicación TCP (ClienteNotificaciones)", "estado": "No iniciado", "identificador": None, "actualizado": None},
    "stock": {"nombre": "Monitor de stock bajo (MonitorStockBajo)", "estado": "No iniciado", "identificador": None, "actualizado": None, "ultima_revision": None, "total_alertas": 0, "ultimo_error": None},
}


def actualizar(clave, estado, identificador=None, **detalles):
    with _lock:
        if clave not in _estados:
            return
        _estados[clave]["estado"] = estado
        if identificador is not None:
            _estados[clave]["identificador"] = identificador
        _estados[clave]["actualizado"] = datetime.now().strftime("%H:%M:%S")
        for campo, valor in detalles.items():
            if campo in _estados[clave]:
                _estados[clave][campo] = valor


def obtener_estados():
    with _lock:
        return {k: dict(v) for k, v in _estados.items()}
