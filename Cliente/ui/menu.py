from .componentes import *
from .catalogos import VentanaCRUD
from .productos import VentanaProductos
from .movimientos import VentanaMovimientos
from .comunicacion import VentanaComunicacion
from .dashboard import Dashboard
from .diagnostico import VentanaDiagnosticoHilos
from .alertas import VentanaAlertasStock
from alertas_stock import MonitorStockBajo


class Menu(QMainWindow):
    """Ventana principal: dashboard inicial y navegación interna por módulos."""
    def __init__(self, usuario):
        super().__init__()
        self.setWindowTitle("Sistema de inventario")
        self.resize(1280, 820)
        self.setMinimumSize(1020, 680)
        self.usuario = str(usuario.get("NombreUsuario", "usuario"))
        self.module_pages = {}
        self.nav_buttons = {}

        central = QWidget()
        central.setObjectName("appCentral")
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        # Navegación lateral propia: evita incompatibilidades entre versiones
        # de NavigationInterface y mantiene siempre visibles las opciones.
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(232)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(16, 22, 16, 18)
        side.setSpacing(9)

        brand = QLabel("INVENTARIO")
        brand.setObjectName("brand")
        side.addWidget(brand)
        caption = QLabel("SISTEMA DE GESTIÓN")
        caption.setObjectName("sideCaption")
        side.addWidget(caption)
        side.addSpacing(22)
        menu_label = QLabel("MENÚ PRINCIPAL")
        menu_label.setObjectName("sideCaption")
        side.addWidget(menu_label)

        opciones = [
            ("⌂   Inicio", "Inicio"),
            ("↕   Movimientos", "Movimientos"),
            ("▤   Productos", "Productos"),
            ("▦   Categorías", "Categorias"),
            ("▣   Proveedores", "Proveedores"),
            ("⚠   Alertas de stock", "Alertas"),
            ("⇄   Comunicación TCP", "TCP"),
            ("⚙   Diagnóstico de hilos", "Hilos"),
        ]
        for texto, tipo in opciones:
            # Navegación con botón Qt nativo para evitar el fondo gris
            # que algunas versiones de QFluentWidgets aplican por defecto.
            boton = QtPushButton(texto)
            boton.setObjectName("navButton")
            boton.setCheckable(True)
            boton.setMinimumHeight(42)
            boton.setCursor(Qt.PointingHandCursor)
            boton.clicked.connect(lambda checked=False, t=tipo: self.mostrar_modulo(t))
            self.nav_buttons[tipo] = boton
            side.addWidget(boton)

        side.addStretch()
        usuario_lbl = QLabel("Sesión: " + str(usuario.get("Nombre", "Usuario")))
        usuario_lbl.setObjectName("sessionLabel")
        usuario_lbl.setWordWrap(True)
        side.addWidget(usuario_lbl)
        cerrar = QPushButton("Cerrar sesión")
        cerrar.setObjectName("logoutButton")
        cerrar.setMinimumHeight(40)
        cerrar.clicked.connect(self.close)
        side.addWidget(cerrar)
        root.addWidget(sidebar)

        content = QWidget()
        content.setObjectName("contentArea")
        content_layout = QVBoxLayout(content)
        # Se elimina la barra superior global para aprovechar toda la altura
        # disponible en cada módulo. Cada pantalla conserva su propio título.
        content_layout.setContentsMargins(8, 8, 8, 8)
        content_layout.setSpacing(0)

        self.stack = QStackedWidget()
        self.stack.setObjectName("moduleStack")
        content_layout.addWidget(self.stack, 1)
        root.addWidget(content, 1)

        # La aplicación entra primero al dashboard, no directamente a Movimientos.
        self.mostrar_modulo("Inicio")

        self.toast = QLabel(self)
        self.toast.setWordWrap(True)
        self.toast.setObjectName("toast")
        self.toast.hide()
        self.notificaciones = ClienteNotificaciones()
        self.notificaciones.conectado.connect(lambda m: self.statusBar().showMessage(m, 5000))
        self.notificaciones.desconectado.connect(lambda m: self.statusBar().showMessage(m, 5000))
        self.notificaciones.error.connect(lambda m: self.statusBar().showMessage(m, 8000))
        self.notificaciones.evento.connect(self.mostrar_notificacion)
        self.notificaciones.start()
        self.monitor_stock = MonitorStockBajo(intervalo_segundos=10, parent=self)
        self.monitor_stock.alertas_actualizadas.connect(self.actualizar_alertas_stock)
        self.monitor_stock.error.connect(lambda m: self.statusBar().showMessage("No se pudieron consultar alertas: " + m, 8000))
        self.monitor_stock.start()

    def mostrar_modulo(self, tipo):
        if tipo not in self.module_pages:
            if tipo == "Inicio":
                pagina = Dashboard(self.mostrar_modulo, self)
            elif tipo == "Movimientos":
                pagina = VentanaMovimientos(self)
            elif tipo == "Productos":
                pagina = VentanaProductos(self)
            elif tipo in ("Categorias", "Proveedores"):
                pagina = VentanaCRUD(tipo, self)
            elif tipo == "Alertas":
                pagina = VentanaAlertasStock(self, self.monitor_stock.solicitar_actualizacion)
            elif tipo == "TCP":
                pagina = VentanaComunicacion(self)
            elif tipo == "Hilos":
                pagina = VentanaDiagnosticoHilos(self)
            else:
                return
            pagina.setParent(self.stack)
            pagina.setObjectName("page_" + tipo.lower())
            self.stack.addWidget(pagina)
            self.module_pages[tipo] = pagina

        self.stack.setCurrentWidget(self.module_pages[tipo])
        if tipo == "Alertas" and hasattr(self, "monitor_stock"):
            self.monitor_stock.solicitar_actualizacion()
        titulos = {
            "Inicio": "Inicio", "Movimientos": "Movimientos de inventario",
            "Productos": "Gestión de productos", "Categorias": "Gestión de categorías",
            "Proveedores": "Gestión de proveedores", "Alertas": "Alertas de stock bajo", "TCP": "Comunicación TCP",
            "Hilos": "Diagnóstico de hilos"
        }
        for nombre, boton in self.nav_buttons.items():
            activo = nombre == tipo
            boton.setChecked(activo)
            # El estado checked controla el resaltado; el nombre del estilo permanece fijo.
            boton.setObjectName("navButton")
            boton.style().unpolish(boton)
            boton.style().polish(boton)
        self.statusBar().showMessage("Sección activa: " + titulos.get(tipo, tipo), 2500)

    def actualizar_alertas_stock(self, alertas):
        pagina = self.module_pages.get("Alertas")
        if pagina:
            pagina.actualizar_alertas(alertas)
        total = len(alertas)
        self.statusBar().showMessage((f"⚠ {total} producto(s) con stock bajo" if total else "Existencias verificadas: sin alertas"), 5000)

    def mostrar_notificacion(self, evento):
        # Cada evento invalida los módulos afectados para que todas las
        # instancias reflejen los cambios hechos desde cualquier cliente.
        entidad = str(evento.get("entity") or "").lower()

        pagina_productos = self.module_pages.get("Productos")
        pagina_movimientos = self.module_pages.get("Movimientos")
        pagina_categorias = self.module_pages.get("Categorias")
        pagina_proveedores = self.module_pages.get("Proveedores")

        if entidad == "categoria":
            if pagina_categorias is not None:
                pagina_categorias.cargar()
            # Las categorías aparecen en los combos de productos y pueden
            # cambiar el nombre visible en las tablas de productos.
            if pagina_productos is not None:
                pagina_productos.cargar_auxiliares()
                pagina_productos.cargar()
            if pagina_movimientos is not None:
                pagina_movimientos.recargar()

        elif entidad == "proveedor":
            if pagina_proveedores is not None:
                pagina_proveedores.cargar()
            if pagina_productos is not None:
                pagina_productos.cargar_auxiliares()
                pagina_productos.cargar()
            if pagina_movimientos is not None:
                pagina_movimientos.recargar()

        elif entidad == "producto":
            if pagina_productos is not None:
                pagina_productos.cargar_auxiliares()
                pagina_productos.cargar()
            if pagina_movimientos is not None:
                pagina_movimientos.recargar()
            if hasattr(self, "monitor_stock"):
                self.monitor_stock.solicitar_actualizacion()

        elif entidad == "movimiento":
            # El movimiento cambia stock, historial, indicadores y alertas.
            if pagina_productos is not None:
                pagina_productos.cargar()
            if pagina_movimientos is not None:
                pagina_movimientos.recargar()
            if hasattr(self, "monitor_stock"):
                self.monitor_stock.solicitar_actualizacion()

        d = evento.get("details") or {}
        actor = str(d.get("usuario", "Alguien")).strip()
        entidad = {"producto":"el producto", "categoria":"la categoría", "proveedor":"el proveedor", "movimiento":"un movimiento de inventario"}.get(evento.get("entity"), "un registro")
        accion = {"created":"agregó", "updated":"modificó", "deleted":"eliminó"}.get(evento.get("action"), "actualizó")
        nombre = d.get("nombre")
        texto = f"{actor} {accion} {entidad}" + (f": {nombre}" if nombre else "")
        self.toast.setText("🔔  " + texto)
        self.toast.adjustSize()
        self.toast.move(max(12, self.width()-self.toast.width()-20), 18)
        self.toast.show()
        self.toast.raise_()
        QTimer.singleShot(6500, self.toast.hide)
        self.statusBar().showMessage(texto, 8000)

    def closeEvent(self, event):
        if self.notificaciones.isRunning():
            self.notificaciones.detener()
        if hasattr(self, "monitor_stock") and self.monitor_stock.isRunning():
            self.monitor_stock.detener()
        event.accept()
