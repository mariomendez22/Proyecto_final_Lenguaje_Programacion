import threading """Panel visual para evidenciar los hilos reales utilizados por la aplicación."""
from .componentes import *
from diagnostico_hilos import obtener_estados

class VentanaDiagnosticoHilos(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("diagnosticoPage")
        self.hilo_principal_id = threading.get_ident()

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 20, 22, 20)
        root.setSpacing(14)

        titulo = QLabel("Diagnóstico de hilos")
        titulo.setObjectName("pageTitle")
        root.addWidget(titulo)
        descripcion = QLabel(
            "Monitoreo de los hilos utilizados por la aplicación. Los identificadores "
            "se obtienen de los procesos reales, no son valores de ejemplo."
        )
        descripcion.setObjectName("muted")
        descripcion.setWordWrap(True)
        root.addWidget(descripcion)

        self.tarjetas = {}
        grid = QGridLayout()
        grid.setSpacing(12)
        definiciones = [
            ("principal", "Hilo principal", "Interfaz gráfica PySide6", 0, 0),
            ("autenticacion", "Hilo de autenticación", "AuthWorker · QThread", 0, 1),
            ("tcp", "Hilo de comunicación TCP", "ClienteNotificaciones · QThread", 1, 0),
            ("stock", "Monitor de stock bajo", "MonitorStockBajo · QThread", 1, 1),
        ]
        for clave, nombre, detalle, fila, columna in definiciones:
            tarjeta = QFrame()
            tarjeta.setObjectName("formCard")
            layout = QVBoxLayout(tarjeta)
            layout.setContentsMargins(17, 15, 17, 15)
            layout.setSpacing(7)
            lbl_nombre = QLabel(nombre)
            lbl_nombre.setObjectName("sectionTitle")
            lbl_detalle = QLabel(detalle)
            lbl_detalle.setObjectName("muted")
            lbl_estado = QLabel("Consultando…")
            lbl_estado.setStyleSheet("font-weight: 700; color: #16734f;")
            lbl_id = QLabel("ID del hilo: —")
            lbl_id.setTextInteractionFlags(Qt.TextSelectableByMouse)
            lbl_actualizado = QLabel("")
            lbl_actualizado.setObjectName("muted")
            layout.addWidget(lbl_nombre)
            layout.addWidget(lbl_detalle)
            layout.addSpacing(4)
            layout.addWidget(lbl_estado)
            layout.addWidget(lbl_id)
            layout.addWidget(lbl_actualizado)
            grid.addWidget(tarjeta, fila, columna)
            self.tarjetas[clave] = (lbl_estado, lbl_id, lbl_actualizado)
        root.addLayout(grid)

        fila_botones = QHBoxLayout()
        self.ultima_actualizacion = QLabel("")
        self.ultima_actualizacion.setObjectName("muted")
        fila_botones.addWidget(self.ultima_actualizacion)
        fila_botones.addStretch()
        refrescar = QPushButton("Actualizar diagnóstico")
        refrescar.setObjectName("secondaryButton")
        refrescar.clicked.connect(self.actualizar)
        fila_botones.addWidget(refrescar)
        root.addLayout(fila_botones)

        nota = QLabel(
            "El monitor de stock se inicia automáticamente al abrir el menú principal y consulta "
            "las existencias en segundo plano. La última revisión y el número de alertas se muestran "
            "en su tarjeta; si aparece un error, coloca el cursor sobre el detalle para consultarlo."
        )
        nota.setObjectName("infoNote")
        nota.setWordWrap(True)
        root.addWidget(nota)
        root.addStretch()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.actualizar)
        self.timer.start(1000)
        self.actualizar()

    def actualizar(self):
        estados = obtener_estados()
        self._mostrar("principal", "Activo", self.hilo_principal_id, "Hilo de la interfaz")
        for clave in ("autenticacion", "tcp", "stock"):
            dato = estados[clave]
            self._mostrar(clave, dato["estado"], dato["identificador"], dato["actualizado"])
        stock = estados["stock"]
        lbl_estado, lbl_id, lbl_actualizado = self.tarjetas["stock"]
        resumen = f"Última revisión: {stock.get('ultima_revision') or 'Pendiente'} · Productos con alerta: {stock.get('total_alertas', 0)}"
        lbl_actualizado.setText(resumen)
        if stock.get("ultimo_error"):
            lbl_actualizado.setToolTip(str(stock["ultimo_error"]))
        from datetime import datetime
        self.ultima_actualizacion.setText("Última actualización: " + datetime.now().strftime("%H:%M:%S"))

    def _mostrar(self, clave, estado, identificador, actualizado):
        lbl_estado, lbl_id, lbl_actualizado = self.tarjetas[clave]
        lbl_estado.setText("●  " + str(estado))
        lbl_id.setText("ID del hilo: " + (str(identificador) if identificador is not None else "Aún no registrado"))
        lbl_actualizado.setText(("Último cambio: " + str(actualizado)) if actualizado else "")
        color = "#16734f" if estado in ("Activo", "Ejecutando", "Finalizado") else "#8a6d1d"
        if "error" in str(estado).lower() or estado == "Detenido":
            color = "#9b3d3d"
        lbl_estado.setStyleSheet(f"font-weight: 700; color: {color};")
