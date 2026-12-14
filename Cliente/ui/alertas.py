"""Módulo visual de productos que requieren reabastecimiento."""
from .componentes import *

class VentanaAlertasStock(QWidget):
    def __init__(self, parent=None, solicitar_actualizacion=None):
        super().__init__(parent)
        self.solicitar_actualizacion = solicitar_actualizacion
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 18, 24, 18)
        root.setSpacing(12)

        encabezado = QHBoxLayout()
        titulo = QLabel("Alertas de stock bajo")
        titulo.setObjectName("pageTitle")
        encabezado.addWidget(titulo)
        encabezado.addStretch()
        self.btn_actualizar = QPushButton("↻  Actualizar ahora")
        self.btn_actualizar.setObjectName("primaryButton")
        self.btn_actualizar.setMinimumHeight(40)
        self.btn_actualizar.clicked.connect(self.actualizar_ahora)
        encabezado.addWidget(self.btn_actualizar)
        root.addLayout(encabezado)

        descripcion = QLabel("Productos cuya existencia es igual o inferior al stock mínimo. La consulta automática se ejecuta en segundo plano cada 10 segundos.")
        descripcion.setObjectName("muted")
        descripcion.setWordWrap(True)
        root.addWidget(descripcion)

        self.resumen = QLabel("Consultando existencias…")
        self.resumen.setObjectName("sectionTitle")
        self.resumen.setMinimumHeight(36)
        root.addWidget(self.resumen)

        self.tabla = QTableWidget(0, 6)
        self.tabla.setObjectName("dataTable")
        self.tabla.setHorizontalHeaderLabels(["ID", "Producto", "Existencia", "Stock mínimo", "Faltante", "Proveedor"])
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.verticalHeader().setDefaultSectionSize(42)
        self.tabla.horizontalHeader().setMinimumHeight(44)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla.setMinimumHeight(380)
        root.addWidget(self.tabla, 5)

        self.nota = QLabel("Configura el stock mínimo desde el módulo Productos. Al registrar entradas o salidas, las alertas se actualizarán automáticamente en el siguiente ciclo o al pulsar Actualizar ahora.")
        self.nota.setObjectName("infoNote")
        self.nota.setWordWrap(True)
        root.addWidget(self.nota)

    def actualizar_ahora(self):
        self.resumen.setText("Consultando existencias…")
        if self.solicitar_actualizacion:
            self.solicitar_actualizacion()

    def actualizar_alertas(self, alertas):
        self.tabla.setRowCount(len(alertas))
        for fila, p in enumerate(alertas):
            valores = [p.get("IdProducto"), p.get("Nombre"), p.get("Existencia"), p.get("StockMinimo"), p.get("Faltante"), p.get("Proveedor")]
            for col, valor in enumerate(valores):
                item = QTableWidgetItem(str(valor if valor is not None else ""))
                if col in (0, 2, 3, 4):
                    item.setTextAlignment(Qt.AlignCenter)
                self.tabla.setItem(fila, col, item)
        cantidad = len(alertas)
        self.resumen.setText(f"⚠  {cantidad} producto(s) requieren atención" if cantidad else "✓  No hay productos con stock bajo")
        self.resumen.setStyleSheet("font-weight: 700; color: " + ("#a45b18" if cantidad else "#16734f"))
