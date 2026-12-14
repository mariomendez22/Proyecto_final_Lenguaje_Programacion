from .componentes import *

class VentanaMovimientos(QWidget):
    """Registro de entradas/salidas con actualización automática de existencias."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.dao = MovimientoDAO()
        self.productos = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 20, 26, 22)
        layout.setSpacing(13)

        titulo = QLabel("Movimientos de inventario")
        titulo.setObjectName("pageTitle")
        subtitulo = QLabel("Registra entradas y salidas. Las existencias se actualizan automáticamente.")
        subtitulo.setObjectName("muted")
        layout.addWidget(titulo)
        layout.addWidget(subtitulo)

        indicadores = QHBoxLayout()
        indicadores.setSpacing(12)
        self.indicadores = {}
        for clave, encabezado, color in [
            ("productos", "Productos registrados", "#2563EB"),
            ("existencias", "Unidades en existencia", "#0F9D78"),
            ("movimientos", "Movimientos registrados", "#8B5CF6")
        ]:
            tarjeta = CardWidget()
            tarjeta.setObjectName("metricCard")
            tarjeta_layout = QVBoxLayout(tarjeta)
            tarjeta_layout.setContentsMargins(18, 14, 18, 14)
            etiqueta = QLabel(encabezado)
            etiqueta.setObjectName("metricCaption")
            valor = QLabel("0")
            valor.setObjectName("metricValue")
            valor.setStyleSheet(f"color: {color};")
            tarjeta_layout.addWidget(etiqueta)
            tarjeta_layout.addWidget(valor)
            indicadores.addWidget(tarjeta, 1)
            self.indicadores[clave] = valor
        layout.addLayout(indicadores)

        panel = CardWidget()
        panel.setObjectName("formCard")
        panel_row = QHBoxLayout(panel)
        panel_row.setContentsMargins(20, 18, 20, 18)
        panel_row.setSpacing(20)

        form = QGridLayout()
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(9)

        form.addWidget(self._label("Producto"), 0, 0)
        self.producto = QComboBox()
        self.producto.currentIndexChanged.connect(self.actualizar_existencia)
        form.addWidget(self.producto, 1, 0, 1, 2)

        form.addWidget(self._label("Tipo de movimiento"), 0, 2)
        self.tipo = QComboBox()
        self.tipo.addItem("Entrada", "ENTRADA")
        self.tipo.addItem("Salida", "SALIDA")
        form.addWidget(self.tipo, 1, 2)

        form.addWidget(self._label("Cantidad"), 2, 0)
        self.cantidad = QSpinBox()
        self.cantidad.setRange(1, 2147483647)
        self.cantidad.setValue(1)
        form.addWidget(self.cantidad, 3, 0)

        form.addWidget(self._label("Existencia actual"), 2, 1)
        self.stock = QLabel("—")
        self.stock.setObjectName("muted")
        self.stock.setStyleSheet("font-size: 12pt; font-weight: 700;")
        form.addWidget(self.stock, 3, 1)

        form.addWidget(self._label("Motivo"), 2, 2)
        self.motivo = EditableComboBox()
        self.motivo.addItems([
            "Compra / Reposición", "Venta", "Consumo interno",
            "Devolución", "Merma / Daño", "Ajuste de inventario", "Otro"
        ])
        form.addWidget(self.motivo, 3, 2)

        form.addWidget(self._label("Observaciones"), 4, 0)
        self.observaciones = QTextEdit()
        self.observaciones.setPlaceholderText("Información adicional (opcional)")
        self.observaciones.setMaximumHeight(70)
        form.addWidget(self.observaciones, 5, 0, 1, 3)

        panel_row.addLayout(form, 1)
        acciones = QVBoxLayout()
        acciones.setSpacing(15)
        acciones.addStretch()
        guardar = PrimaryPushButton("✓  Registrar movimiento")
        guardar.setObjectName("successButton")
        guardar.setMinimumWidth(190)
        guardar.setMinimumHeight(42)
        guardar.clicked.connect(self.registrar)
        actualizar = QPushButton("↻  Actualizar datos")
        actualizar.setObjectName("secondaryButton")
        actualizar.setMinimumWidth(190)
        actualizar.setMinimumHeight(42)
        actualizar.clicked.connect(self.recargar)
        acciones.addWidget(guardar)
        acciones.addWidget(actualizar)
        acciones.addStretch()
        panel_row.addLayout(acciones)
        layout.addWidget(panel)

        historial_titulo = QLabel("Historial de movimientos")
        historial_titulo.setObjectName("sectionTitle")
        layout.addWidget(historial_titulo)

        self.tabla = QTableWidget()
        self.tabla.setObjectName("dataTable")
        self.tabla.setColumnCount(8)
        self.tabla.setHorizontalHeaderLabels([
            "Fecha", "Producto", "Tipo", "Cantidad", "Motivo",
            "Usuario", "Existencia actual", "Observaciones"
        ])
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setMinimumHeight(300)
        self.tabla.verticalHeader().setDefaultSectionSize(42)
        self.tabla.horizontalHeader().setMinimumHeight(46)
        layout.addWidget(self.tabla, 5)

        self.recargar()

    @staticmethod
    def _label(texto):
        label = QLabel(texto)
        label.setObjectName("fieldLabel")
        return label

    def recargar(self):
        try:
            self.cargar_productos()
            self.cargar_historial()
            self.actualizar_indicadores()
        except Exception as exc:
            mostrar_error(self, f"No se pudieron cargar los movimientos: {exc}")

    def actualizar_indicadores(self):
        total_productos = len(self.productos)
        total_existencias = sum(int(p.get("Existencia") or 0) for p in self.productos)
        total_movimientos = self.tabla.rowCount()
        self.indicadores["productos"].setText(f"{total_productos:,}")
        self.indicadores["existencias"].setText(f"{total_existencias:,}")
        self.indicadores["movimientos"].setText(f"{total_movimientos:,}")

    def cargar_productos(self):
        seleccionado = self.producto.currentData()
        self.productos = ProductoDAO().listar()
        self.producto.blockSignals(True)
        self.producto.clear()
        for p in self.productos:
            self.producto.addItem(
                f'{p["Nombre"]}  (existencia: {p["Existencia"]})',
                p["IdProducto"]
            )
        if seleccionado is not None:
            idx = self.producto.findData(seleccionado)
            if idx >= 0:
                self.producto.setCurrentIndex(idx)
        self.producto.blockSignals(False)
        self.actualizar_existencia()

    def actualizar_existencia(self):
        pid = self.producto.currentData()
        producto = next((p for p in self.productos if p["IdProducto"] == pid), None)
        self.stock.setText(str(producto["Existencia"]) if producto else "—")

    def cargar_historial(self):
        movimientos = self.dao.listar()
        self.tabla.setRowCount(len(movimientos))
        for r, m in enumerate(movimientos):
            fecha = m.get("Fecha")
            if hasattr(fecha, "strftime"):
                fecha = fecha.strftime("%Y-%m-%d %H:%M:%S")
            valores = [
                str(fecha or ""), str(m.get("Producto") or ""),
                "Entrada" if m.get("Tipo") == "ENTRADA" else "Salida",
                str(m.get("Cantidad") or ""), str(m.get("Motivo") or ""),
                str(m.get("Usuario") or ""), str(m.get("ExistenciaActual") or 0),
                str(m.get("Observaciones") or "")
            ]
            for c, valor in enumerate(valores):
                self.tabla.setItem(r, c, QTableWidgetItem(valor))
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.tabla.horizontalHeader().setStretchLastSection(True)

    def registrar(self):
        producto_id = self.producto.currentData()
        motivo = self.motivo.currentText().strip()
        if producto_id is None:
            informar(self, "Primero registra al menos un producto.")
            return
        if len(motivo) < 2:
            informar(self, "Escribe el motivo del movimiento.")
            return

        tipo = self.tipo.currentData()
        cantidad = self.cantidad.value()
        nombre = self.producto.currentText().split("  (existencia:")[0]
        confirmacion = QMessageBox.question(
            self, "Confirmar movimiento",
            f"¿Confirmas la {'entrada' if tipo == 'ENTRADA' else 'salida'} de "
            f"{cantidad} unidad(es) de {nombre}?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if confirmacion != QMessageBox.Yes:
            return

        try:
            resultado = self.dao.registrar(
                int(producto_id), tipo, cantidad, motivo,
                self.observaciones.toPlainText().strip()
            )
            mostrar_exito(
                self,
                f"Movimiento registrado correctamente.\n"
                f"Producto: {resultado.get('producto', nombre)}\n"
                f"Existencia anterior: {resultado.get('existenciaAnterior')}\n"
                f"Nueva existencia: {resultado.get('existenciaNueva')}"
            )
            self.cantidad.setValue(1)
            self.observaciones.clear()
            self.recargar()
        except Exception as exc:
            mostrar_error(self, f"No se pudo registrar el movimiento: {exc}")


