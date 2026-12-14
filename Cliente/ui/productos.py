from .componentes import *

class VentanaProductos(QWidget):
    """Gestión de productos; captura importe y moneda originales."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.dao = ProductoDAO()
        self.rows = []
        self.visible_rows = []

        layout = QVBoxLayout(self)
        # Márgenes más generosos para que el contenido no quede pegado a los bordes.
        layout.setContentsMargins(22, 16, 22, 24)
        layout.setSpacing(9)

        titulo = QLabel("Gestión de productos")
        titulo.setObjectName("pageTitle")
        subtitulo = QLabel("Registra productos y administra sus existencias y precios.")
        subtitulo.setObjectName("muted")
        layout.addWidget(titulo)
        layout.addWidget(subtitulo)

        panel = CardWidget()
        panel.setObjectName("formCard")
        panel_row = QHBoxLayout(panel)
        panel_row.setContentsMargins(18, 14, 18, 14)
        panel_row.setSpacing(16)

        form_container = QVBoxLayout()
        form_container.setSpacing(8)
        encabezado = QLabel("Información del producto")
        encabezado.setObjectName("sectionTitle")
        form_container.addWidget(encabezado)

        # Cada campo agrupa su etiqueta y control en una misma celda vertical.
        # Esto evita que las etiquetas se encimen con el control de la fila anterior.
        form = QGridLayout()
        form.setHorizontalSpacing(20)
        form.setVerticalSpacing(10)
        form.setColumnStretch(0, 1)
        form.setColumnStretch(1, 1)

        self.id = QLineEdit()
        self.id.setReadOnly(True)
        self.id.setPlaceholderText("Se asigna automáticamente")
        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Ej. Laptop Lenovo")
        self.precio_original = QLineEdit("0.00")
        self.precio_original.setPlaceholderText("0.00")
        self.moneda = QComboBox()
        self.moneda.addItems(MONEDAS)
        self.moneda.setCurrentText("MXN")
        self.existencia = QSpinBox()
        self.existencia.setMaximum(2147483647)
        self.stock_minimo = QSpinBox()
        self.stock_minimo.setRange(0, 2147483647)
        self.stock_minimo.setValue(5)
        self.categoria = QComboBox()
        self.proveedor = QComboBox()

        campos = [
            ("ID", self.id, 0, 0), ("Nombre del producto", self.nombre, 0, 1),
            ("Precio original", self.precio_original, 1, 0), ("Moneda", self.moneda, 1, 1),
            ("Existencia", self.existencia, 2, 0), ("Categoría", self.categoria, 2, 1),
            ("Stock mínimo para alertas", self.stock_minimo, 3, 0), ("Proveedor", self.proveedor, 3, 1)
        ]
        for etiqueta, widget, fila, columna in campos:
            celda = QVBoxLayout()
            celda.setContentsMargins(0, 0, 0, 0)
            celda.setSpacing(4)
            label = QLabel(etiqueta)
            label.setObjectName("fieldLabel")
            celda.addWidget(label)
            widget.setMinimumHeight(42)
            celda.addWidget(widget)
            form.addLayout(celda, fila, columna)

        form_container.addLayout(form)
        panel_row.addLayout(form_container, 1)

        acciones = QVBoxLayout()
        acciones.setSpacing(10)
        acciones.addStretch()
        self.btn_agregar = QPushButton("＋  Agregar")
        self.btn_agregar.setObjectName("successButton")
        self.btn_agregar.clicked.connect(self.agregar)
        self.btn_modificar = QPushButton("✎  Modificar")
        self.btn_modificar.setObjectName("primaryButton")
        self.btn_modificar.clicked.connect(self.modificar)
        self.btn_eliminar = QPushButton("⌫  Eliminar")
        self.btn_eliminar.setObjectName("dangerButton")
        self.btn_eliminar.clicked.connect(self.eliminar)
        self.btn_limpiar = QPushButton("↺  Limpiar")
        self.btn_limpiar.setObjectName("secondaryButton")
        self.btn_limpiar.clicked.connect(self.limpiar)
        for boton in (self.btn_agregar, self.btn_modificar, self.btn_eliminar, self.btn_limpiar):
            boton.setMinimumWidth(155)
            boton.setMinimumHeight(40)
            acciones.addWidget(boton)
        acciones.addStretch()
        panel_row.addLayout(acciones)
        self.actualizar_botones()
        panel.setMinimumHeight(0)
        panel.setMaximumHeight(365)
        layout.addWidget(panel, 0)

        barra_busqueda = QHBoxLayout()
        barra_busqueda.setSpacing(14)
        etiqueta_busqueda = QLabel("Productos registrados")
        etiqueta_busqueda.setObjectName("sectionTitle")
        barra_busqueda.addWidget(etiqueta_busqueda)
        barra_busqueda.addStretch()
        self.buscar = QLineEdit()
        self.buscar.setObjectName("searchInput")
        self.buscar.setPlaceholderText("Buscar por nombre, categoría o proveedor...")
        self.buscar.setMaximumWidth(420)
        self.buscar.setMinimumHeight(42)
        self.buscar.textChanged.connect(self.filtrar_tabla)
        barra_busqueda.addWidget(self.buscar)
        layout.addLayout(barra_busqueda)

        self.tabla = QTableWidget()
        self.tabla.setObjectName("dataTable")
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.verticalHeader().setDefaultSectionSize(42)
        self.tabla.horizontalHeader().setMinimumHeight(46)
        self.tabla.cellClicked.connect(self.seleccionar)
        self.tabla.setMinimumHeight(240)
        self.tabla.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.tabla.setVerticalScrollMode(QAbstractItemView.ScrollPerItem)
        layout.addWidget(self.tabla, 1)

        self.cargar_auxiliares()
        self.cargar()

    def cargar_auxiliares(self):
        self.categoria.clear()
        self.proveedor.clear()
        for row in CategoriaDAO().listar():
            self.categoria.addItem(row["Nombre"], row["IdCategoria"])
        for row in ProveedorDAO().listar():
            self.proveedor.addItem(row["Nombre"], row["IdProveedor"])

    def datos(self):
        nombre = self.nombre.text().strip()
        if not nombre:
            raise ValueError("Escribe el nombre del producto")
        try:
            precio = Decimal(self.precio_original.text().strip())
        except (InvalidOperation, ValueError):
            raise ValueError("Escribe un precio numérico válido")
        if not precio.is_finite() or precio < 0 or precio > Decimal("99999999.99"):
            raise ValueError("El precio debe estar entre 0 y 99,999,999.99")
        if self.categoria.currentData() is None or self.proveedor.currentData() is None:
            raise ValueError("Selecciona categoría y proveedor")
        return {
            "nombre": nombre, "precio": str(precio.quantize(Decimal("0.01"))),
            "moneda": self.moneda.currentText(), "existencia": self.existencia.value(),
            "stock_minimo": self.stock_minimo.value(),
            "categoria": self.categoria.currentData(), "proveedor": self.proveedor.currentData()
        }

    def guardar(self, modificar=False):
        try:
            d = self.datos()
            if modificar:
                if not self.id.text():
                    raise ValueError("Selecciona un producto")
                resultado = self.dao.modificar(int(self.id.text()), d["nombre"], d["precio"],
                    d["moneda"], d["existencia"], d["stock_minimo"], d["categoria"], d["proveedor"])
            else:
                resultado = self.dao.agregar(d["nombre"], d["precio"], d["moneda"],
                    d["existencia"], d["stock_minimo"], d["categoria"], d["proveedor"])
            info = resultado.get("conversion") or {}
            detalle = ""
            if info:
                detalle = (f"\nPrecio guardado: ${float(info.get('precioMXN', 0)):,.2f} MXN"
                           f"\nTasa: 1 {d['moneda']} = {float(info.get('tipoCambio', 1)):.6f} MXN")
            mostrar_exito(self, ("Producto modificado" if modificar else "Producto agregado") +
                           " correctamente." + detalle)
            self.cargar()
            self.limpiar()
        except Exception as exc:
            mostrar_error(self, f"No se pudo guardar el producto: {exc}")

    def agregar(self): self.guardar(False)
    def modificar(self): self.guardar(True)

    def eliminar(self):
        if not self.id.text():
            informar(self, "Selecciona un producto")
            return
        if QMessageBox.question(self, "Confirmar", "¿Deseas eliminar este producto?") != QMessageBox.Yes:
            return
        try:
            self.dao.eliminar(int(self.id.text()))
            mostrar_exito(self, "Producto eliminado correctamente.")
            self.cargar()
            self.limpiar()
        except Exception as exc:
            mostrar_error(self, str(exc))

    def cargar(self):
        self.rows = self.dao.listar()
        self.filtrar_tabla()

    def filtrar_tabla(self):
        columnas = ["IdProducto", "Nombre", "Precio", "Existencia", "StockMinimo", "Categoria", "Proveedor"]
        consulta = self.buscar.text().strip().lower() if hasattr(self, "buscar") else ""
        self.visible_rows = [
            registro for registro in self.rows
            if not consulta or consulta in " ".join(str(registro.get(k, "")) for k in
                ["IdProducto", "Nombre", "Categoria", "Proveedor", "Existencia"]).lower()
        ]
        self.tabla.setColumnCount(len(columnas))
        self.tabla.setHorizontalHeaderLabels(["ID", "Producto", "Precio MXN", "Existencia", "Mínimo", "Categoría", "Proveedor"])
        self.tabla.setRowCount(len(self.visible_rows))
        for r, registro in enumerate(self.visible_rows):
            for c, key in enumerate(columnas):
                valor = registro.get(key)
                if key == "Precio": valor = f"${float(valor or 0):,.2f}"
                self.tabla.setItem(r, c, QTableWidgetItem(str(valor if valor is not None else "")))
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    def seleccionar(self, fila, columna):
        registro = self.visible_rows[fila]
        self.id.setText(str(registro["IdProducto"]))
        self.nombre.setText(str(registro["Nombre"]))
        self.precio_original.setText(str(registro.get("PrecioOriginal") or registro.get("Precio") or "0.00"))
        self.moneda.setCurrentText(registro.get("MonedaOriginal") or "MXN")
        self.existencia.setValue(int(registro.get("Existencia") or 0))
        self.stock_minimo.setValue(int(registro.get("StockMinimo", 5) or 0))
        self.categoria.setCurrentIndex(self.categoria.findData(registro["IdCategoria"]))
        self.proveedor.setCurrentIndex(self.proveedor.findData(registro["IdProveedor"]))
        self.actualizar_botones()

    def actualizar_botones(self):
        modo_edicion = bool(self.id.text().strip())
        self.btn_agregar.setVisible(not modo_edicion)
        self.btn_modificar.setVisible(modo_edicion)
        self.btn_eliminar.setVisible(modo_edicion)
        self.btn_limpiar.setVisible(True)

    def limpiar(self):
        self.id.clear()
        self.nombre.clear()
        self.precio_original.setText("0.00")
        self.moneda.setCurrentText("MXN")
        self.existencia.setValue(0)
        self.stock_minimo.setValue(5)
        self.tabla.clearSelection()
        self.actualizar_botones()


