"""Consulta periódica de alertas de stock en un hilo secundario."""
import threading
from datetime import datetime
from PySide6.QtCore import QThread, Signal
from dao import ProductoDAO
from diagnostico_hilos import actualizar as actualizar_diagnostico


class MonitorStockBajo(QThread):
    alertas_actualizadas = Signal(list)
    error = Signal(str)

    def __init__(self, intervalo_segundos=10, parent=None):
        super().__init__(parent)
        self.intervalo_ms = max(5, int(intervalo_segundos)) * 1000
        self._detener = threading.Event()
        self._consultar_ahora = threading.Event()

    def solicitar_actualizacion(self):
        """Despierta el monitor para consultar sin esperar al siguiente ciclo."""
        self._consultar_ahora.set()

    def run(self):
        identificador = threading.get_ident()
        actualizar_diagnostico("stock", "Activo", identificador)
        while not self._detener.is_set():
            try:
                alertas = ProductoDAO().alertas_stock_bajo()
                total = len(alertas) if isinstance(alertas, list) else 0
                ahora = datetime.now().strftime("%H:%M:%S")
                actualizar_diagnostico(
                    "stock", "Activo", identificador,
                    ultima_revision=ahora, total_alertas=total, ultimo_error=None
                )
                self.alertas_actualizadas.emit(alertas if isinstance(alertas, list) else [])
            except Exception as exc:
                actualizar_diagnostico("stock", "Error de consulta", identificador, ultimo_error=str(exc))
                self.error.emit(str(exc))

            self._consultar_ahora.wait(self.intervalo_ms / 1000)
            self._consultar_ahora.clear()

        actualizar_diagnostico("stock", "Detenido", identificador)

    def detener(self):
        self._detener.set()
        self._consultar_ahora.set()
        if self.isRunning():
            self.wait(5000)
