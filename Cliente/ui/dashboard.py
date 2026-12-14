from .componentes import *


class Dashboard(QWidget):
    """Página de inicio con accesos directos a los módulos del inventario."""
    def __init__(self, navegar, parent=None):
        super().__init__(parent)
        self.navegar = navegar
        root = QVBoxLayout(self)
        root.setContentsMargins(22, 22, 22, 22)
        root.setSpacing(18)

        bienvenida = QLabel("Bienvenido al sistema de inventario")
        bienvenida.setObjectName("pageTitle")
        root.addWidget(bienvenida)
        descripcion = QLabel("Desde este panel puedes acceder a los módulos y administrar la operación del inventario.")
        descripcion.setObjectName("muted")
        descripcion.setWordWrap(True)
        root.addWidget(descripcion)

        resumen = QFrame()
        resumen.setObjectName("formCard")
        resumen_layout = QVBoxLayout(resumen)
        resumen_layout.setContentsMargins(22, 20, 22, 20)
        resumen_layout.setSpacing(8)
        resumen_title = QLabel("Panel principal")
        resumen_title.setObjectName("sectionTitle")
        resumen_layout.addWidget(resumen_title)
        resumen_text = QLabel("Selecciona una sección del menú lateral o utiliza uno de los accesos directos.")
        resumen_text.setObjectName("muted")
        resumen_text.setWordWrap(True)
        resumen_layout.addWidget(resumen_text)
        root.addWidget(resumen)

        titulo = QLabel("Accesos directos")
        titulo.setObjectName("sectionTitle")
        root.addWidget(titulo)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)
        accesos = [
            ("↕", "Movimientos", "Registrar entradas y salidas", "Movimientos"),
            ("▤", "Productos", "Consultar y administrar productos", "Productos"),
            ("▦", "Categorías", "Organizar los productos", "Categorias"),
            ("▣", "Proveedores", "Administrar proveedores", "Proveedores"),
            ("⇄", "Comunicación TCP", "Verificar comunicación en tiempo real", "TCP"),
        ]
        for indice, (simbolo, nombre, detalle, destino) in enumerate(accesos):
            tarjeta = QFrame()
            tarjeta.setObjectName("formCard")
            tarjeta_layout = QVBoxLayout(tarjeta)
            tarjeta_layout.setContentsMargins(18, 16, 18, 16)
            tarjeta_layout.setSpacing(8)
            icono = QLabel(simbolo)
            icono.setObjectName("dashboardIcon")
            tarjeta_layout.addWidget(icono)
            etiqueta = QLabel(nombre)
            etiqueta.setObjectName("sectionTitle")
            tarjeta_layout.addWidget(etiqueta)
            detalle_lbl = QLabel(detalle)
            detalle_lbl.setObjectName("muted")
            detalle_lbl.setWordWrap(True)
            tarjeta_layout.addWidget(detalle_lbl)
            boton = PrimaryPushButton("Abrir sección  →")
            boton.setMinimumHeight(38)
            boton.clicked.connect(lambda checked=False, t=destino: self.navegar(t))
            tarjeta_layout.addWidget(boton)
            grid.addWidget(tarjeta, indice // 2, indice % 2)
        root.addLayout(grid)
        root.addStretch(1)
