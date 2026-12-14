from .componentes import *
from .menu import Menu
from diagnostico_hilos import actualizar as actualizar_diagnostico
import threading

class AuthWorker(QThread):
    resultado = Signal(object)
    error = Signal(str)

    def __init__(self, usuario, clave):
        super().__init__()
        self.usuario = usuario
        self.clave = clave

    def run(self):
        actualizar_diagnostico("autenticacion", "Ejecutando", threading.get_ident())
        try:
            self.resultado.emit(validar_usuario(self.usuario, self.clave))
            actualizar_diagnostico("autenticacion", "Finalizado", threading.get_ident())
        except Exception as exc:
            actualizar_diagnostico("autenticacion", "Finalizado con error", threading.get_ident())
            self.error.emit(str(exc))


class Login(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de inventario - Inicio de sesión")
        self.resize(780, 500)
        self.setMinimumSize(700, 460)

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Panel visual de identidad del sistema.
        panel = QFrame()
        panel.setObjectName("loginBrandPanel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(34, 42, 34, 36)
        panel_layout.setSpacing(16)

        marca = QLabel("INVENTARIO")
        marca.setObjectName("loginBrand")
        panel_layout.addWidget(marca)

        panel_layout.addStretch()
        icono = QLabel("▦")
        icono.setObjectName("loginIcon")
        icono.setAlignment(Qt.AlignCenter)
        panel_layout.addWidget(icono)

        mensaje = QLabel("Controla tu inventario\nde forma sencilla.")
        mensaje.setObjectName("loginWelcome")
        mensaje.setAlignment(Qt.AlignCenter)
        panel_layout.addWidget(mensaje)

        descripcion = QLabel("Administra productos, categorías, proveedores\ny movimientos desde un solo lugar.")
        descripcion.setObjectName("loginDescription")
        descripcion.setAlignment(Qt.AlignCenter)
        descripcion.setWordWrap(True)
        panel_layout.addWidget(descripcion)
        panel_layout.addStretch()

        pie_panel = QLabel("SISTEMA DE GESTIÓN DE INVENTARIO")
        pie_panel.setObjectName("loginPanelFooter")
        pie_panel.setAlignment(Qt.AlignCenter)
        panel_layout.addWidget(pie_panel)
        root.addWidget(panel, 1)

        # Formulario de acceso.
        zona_form = QFrame()
        zona_form.setObjectName("loginFormPanel")
        form_layout = QVBoxLayout(zona_form)
        form_layout.setContentsMargins(48, 48, 48, 42)
        form_layout.setSpacing(12)

        form_layout.addStretch()
        titulo = QLabel("Bienvenido")
        titulo.setObjectName("loginTitle")
        form_layout.addWidget(titulo)

        subtitulo = QLabel("Inicia sesión para continuar")
        subtitulo.setObjectName("loginSubtitle")
        form_layout.addWidget(subtitulo)
        form_layout.addSpacing(18)

        lbl_usuario = QLabel("Usuario")
        lbl_usuario.setObjectName("loginFieldLabel")
        form_layout.addWidget(lbl_usuario)
        self.usuario = QLineEdit()
        self.usuario.setObjectName("loginInput")
        self.usuario.setPlaceholderText("Ingresa tu usuario")
        self.usuario.setMinimumHeight(44)
        self.usuario.returnPressed.connect(self.contrasena_focus)
        form_layout.addWidget(self.usuario)

        lbl_clave = QLabel("Contraseña")
        lbl_clave.setObjectName("loginFieldLabel")
        form_layout.addWidget(lbl_clave)

        fila_clave = QHBoxLayout()
        fila_clave.setSpacing(6)
        self.contrasena = QLineEdit()
        self.contrasena.setObjectName("loginInput")
        self.contrasena.setPlaceholderText("Ingresa tu contraseña")
        self.contrasena.setEchoMode(QLineEdit.Password)
        self.contrasena.setMinimumHeight(44)
        self.contrasena.returnPressed.connect(self.iniciar_sesion)
        fila_clave.addWidget(self.contrasena, 1)

        self.btn_ver_clave = QPushButton("Mostrar")
        self.btn_ver_clave.setObjectName("loginShowPassword")
        self.btn_ver_clave.setCheckable(True)
        self.btn_ver_clave.setMinimumHeight(40)
        self.btn_ver_clave.clicked.connect(self.alternar_contrasena)
        fila_clave.addWidget(self.btn_ver_clave)
        form_layout.addLayout(fila_clave)

        form_layout.addSpacing(12)
        boton = PrimaryPushButton("Iniciar sesión   →")
        boton.setObjectName("loginButton")
        boton.setMinimumHeight(46)
        boton.clicked.connect(self.iniciar_sesion)
        form_layout.addWidget(boton)

        self.estado = QLabel("")
        self.estado.setObjectName("loginHint")
        self.estado.setWordWrap(True)
        form_layout.addWidget(self.estado)

        self.loading = QLabel("◌  Verificando acceso...")
        self.loading.setObjectName("loginLoading")
        self.loading.hide()
        form_layout.addWidget(self.loading)
        self.form_boton = boton
        form_layout.addStretch()

        pie = QLabel("Acceso al sistema")
        pie.setObjectName("loginFooter")
        pie.setAlignment(Qt.AlignCenter)
        form_layout.addWidget(pie)
        root.addWidget(zona_form, 1)

        self.usuario.setFocus()

    def contrasena_focus(self):
        self.contrasena.setFocus()

    def alternar_contrasena(self, visible):
        self.contrasena.setEchoMode(QLineEdit.Normal if visible else QLineEdit.Password)
        self.btn_ver_clave.setText("Ocultar" if visible else "Mostrar")

    def iniciar_sesion(self):
        usuario, clave = self.usuario.text().strip(), self.contrasena.text()
        if not usuario or not clave:
            self.estado.setText("Ingresa tu usuario y contraseña para continuar.")
            return
        if hasattr(self, "login_worker") and self.login_worker.isRunning():
            return

        self.estado.clear()
        self.loading.show()
        self.form_boton.setText("Verificando...")
        self.form_boton.setEnabled(False)
        self.usuario.setEnabled(False)
        self.contrasena.setEnabled(False)
        self.btn_ver_clave.setEnabled(False)

        self.login_worker = AuthWorker(usuario, clave)
        self.login_worker.resultado.connect(self._login_completado)
        self.login_worker.error.connect(self._login_error)
        self.login_worker.start()

    def _restaurar_formulario(self):
        self.loading.hide()
        self.form_boton.setText("Iniciar sesión   →")
        self.form_boton.setEnabled(True)
        self.usuario.setEnabled(True)
        self.contrasena.setEnabled(True)
        self.btn_ver_clave.setEnabled(True)

    def _login_completado(self, datos):
        self._restaurar_formulario()
        if not datos:
            self.estado.setText("Usuario o contraseña incorrectos.")
            self.contrasena.clear()
            self.contrasena.setFocus()
            return
        establecer_usuario_actual(datos.get("NombreUsuario", self.usuario.text().strip()))
        self.menu = Menu(datos)
        self.menu.show()
        self.hide()
        self.menu.destroyed.connect(self._mostrar_login)

    def _login_error(self, detalle):
        self._restaurar_formulario()
        self.estado.setText("No fue posible conectar con el servicio. Verifica la conexión.")
        mostrar_error(self, detalle)

    def _mostrar_login(self):
        self.contrasena.clear()
        self.estado.clear()
        self.show()
        self.usuario.setEnabled(True)
        self.usuario.setFocus()


