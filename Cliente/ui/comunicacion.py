from .componentes import *

class VentanaComunicacion(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Prueba de conexión con el servidor de notificaciones"))
        self.ip = QLineEdit("69.48.183.13")
        self.puerto = QLineEdit("8027")
        fila = QHBoxLayout()
        fila.addWidget(QLabel("IP")); fila.addWidget(self.ip)
        fila.addWidget(QLabel("Puerto")); fila.addWidget(self.puerto)
        layout.addLayout(fila)
        self.registro = QTextEdit()
        self.registro.setReadOnly(True)
        layout.addWidget(self.registro)
        probar = QPushButton("Probar conexión (PING)")
        probar.clicked.connect(self.probar)
        layout.addWidget(probar)

    def probar(self):
        try:
            respuesta = enviar_mensaje(self.ip.text().strip(), int(self.puerto.text()), "ping")
            self.registro.append("Respuesta del servidor: " + respuesta)
        except Exception as exc:
            self.registro.append("Error: " + str(exc))


