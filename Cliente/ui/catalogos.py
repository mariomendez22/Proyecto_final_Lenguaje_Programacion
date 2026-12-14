from .componentes import *

class VentanaCRUD(QWidget):
    """Ventana reutilizable para los catálogos de categorías y proveedores."""
    CONFIG = {
        "Categorias": {
            "titulo": "Gestión de categorías", "dao": CategoriaDAO,
            "campos": ["Nombre", "Descripción"],
            "id": "IdCategoria", "columnas": ["IdCategoria", "Nombre", "Descripcion"]
        },
        "Proveedores": {
            "titulo": "Gestión de proveedores", "dao": ProveedorDAO,
            "campos": ["Nombre", "Teléfono", "Correo", "Dirección"],
            "id": "IdProveedor", "columnas": ["IdProveedor", "Nombre", "Telefono", "Correo", "Direccion"]
        }
    }

    def __init__(self, tipo, parent=None):
        super().__init__(parent)
        self.tipo = tipo
        self.config = self.CONFIG[tipo]
        self.dao = self.config["dao"]()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(14)

        titulo = QLabel(self.config["titulo"])
        titulo.setObjectName("pageTitle")
        subtitulo = QLabel("Administra la información del catálogo.")
        subtitulo.setObjectName("muted")
        layout.addWidget(titulo)
        layout.addWidget(subtitulo)

        panel = CardWidget()
        panel.setObjectName("formCard")
        panel_row = QHBoxLayout(panel)
        panel_row.setContentsMargins(20, 18, 20, 18)
        panel_row.setSpacing(22)

        form = QGridLayout()
        form.setHorizontalSpacing(14)
        form.setVerticalSpacing(10)
        self.id = QLineEdit()
        self.id.setReadOnly(True)
        self.id.setPlaceholderText("Automático")
        form.addWidget(QLabel("ID"), 0, 0)
        form.addWidget(self.id, 0, 1)
        self.inputs = {}
        for fila, nombre in enumerate(self.config["campos"], 1):
            w = QLineEdit()
            w.setPlaceholderText(f"Escribe {nombre.lower()}")
            self.inputs[nombre] = w
            label = QLabel(nombre)
            label.setObjectName("fieldLabel")
            form.addWidget(label, fila, 0)
            form.addWidget(w, fila, 1)
        panel_row.addLayout(form, 1)

        acciones = QVBoxLayout()
        acciones.setSpacing(15)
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
        layout.addWidget(panel)

        encabezado_tabla = QLabel("Registros")
        encabezado_tabla.setObjectName("sectionTitle")
        layout.addWidget(encabezado_tabla)

        self.tabla = QTableWidget()
        self.tabla.setObjectName("dataTable")
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.cellClicked.connect(self.seleccionar)
        self.tabla.setMinimumHeight(320)
        self.tabla.verticalHeader().setDefaultSectionSize(42)
        self.tabla.horizontalHeader().setMinimumHeight(46)
        layout.addWidget(self.tabla, 5)
        self.cargar()

    def valores(self):
        d = {k: w.text().strip() for k, w in self.inputs.items()}
        if not d["Nombre"]:
            raise ValueError("Escribe el nombre")
        if self.tipo == "Proveedores" and d["Correo"] and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", d["Correo"]):
            raise ValueError("Escribe un correo válido")
        return d

    def cargar(self):
        self.rows = self.dao.listar()
        cols = self.config["columnas"]
        self.tabla.setColumnCount(len(cols))
        self.tabla.setHorizontalHeaderLabels(cols)
        self.tabla.setRowCount(len(self.rows))
        for r, registro in enumerate(self.rows):
            for c, key in enumerate(cols):
                self.tabla.setItem(r, c, QTableWidgetItem(str(registro.get(key) or "")))
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    def agregar(self):
        try:
            d = self.valores()
            if self.tipo == "Categorias":
                self.dao.agregar(d["Nombre"], d["Descripción"])
            else:
                self.dao.agregar(d["Nombre"], d["Teléfono"], d["Correo"], d["Dirección"])
            mostrar_exito(self, "Registro agregado correctamente.")
            self.cargar()
            self.limpiar()
        except Exception as exc:
            mostrar_error(self, f"Error al agregar: {exc}")

    def modificar(self):
        try:
            if not self.id.text():
                raise ValueError("Selecciona un registro")
            d = self.valores()
            i = int(self.id.text())
            if self.tipo == "Categorias":
                self.dao.modificar(i, d["Nombre"], d["Descripción"])
            else:
                self.dao.modificar(i, d["Nombre"], d["Teléfono"], d["Correo"], d["Dirección"])
            mostrar_exito(self, "Registro modificado correctamente.")
            self.cargar()
            self.limpiar()
        except Exception as exc:
            mostrar_error(self, f"Error al modificar: {exc}")

    def eliminar(self):
        if not self.id.text():
            informar(self, "Selecciona un registro")
            return
        if QMessageBox.question(self, "Confirmar", "¿Deseas eliminar este registro?") != QMessageBox.Yes:
            return
        try:
            self.dao.eliminar(int(self.id.text()))
            mostrar_exito(self, "Registro eliminado correctamente.")
            self.cargar()
            self.limpiar()
        except Exception as exc:
            mostrar_error(self, f"No se pudo eliminar: {exc}")

    def seleccionar(self, fila, columna):
        registro = self.rows[fila]
        self.id.setText(str(registro[self.config["id"]]))
        mapa = {"Descripción":"Descripcion", "Teléfono":"Telefono", "Dirección":"Direccion"}
        for nombre, widget in self.inputs.items():
            widget.setText(str(registro.get(mapa.get(nombre, nombre)) or ""))
        self.actualizar_botones()

    def actualizar_botones(self):
        modo_edicion = bool(self.id.text().strip())
        self.btn_agregar.setVisible(not modo_edicion)
        self.btn_modificar.setVisible(modo_edicion)
        self.btn_eliminar.setVisible(modo_edicion)
        self.btn_limpiar.setVisible(True)

    def limpiar(self):
        self.id.clear()
        for widget in self.inputs.values():
            widget.clear()
        self.tabla.clearSelection()
        self.actualizar_botones()


