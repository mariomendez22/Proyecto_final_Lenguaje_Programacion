"""Punto de entrada de la aplicación de inventario."""
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QColor
from ui.componentes import FLUENT_WIDGETS_AVAILABLE, Theme, setTheme, setThemeColor
from ui.estilos import STYLE
from ui.login import Login


def main():
    app = QApplication(sys.argv)
    if FLUENT_WIDGETS_AVAILABLE:
        setTheme(Theme.LIGHT)
        setThemeColor(QColor("#2563EB"))
    app.setStyleSheet(STYLE)
    ventana = Login()
    ventana.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
