
import sys
import re
from decimal import Decimal, InvalidOperation
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtWidgets import (
    QApplication, QWidget, QMainWindow, QDialog, QVBoxLayout, QGridLayout,
    QHBoxLayout, QLabel, QLineEdit as QtLineEdit, QPushButton as QtPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QMessageBox, QComboBox as QtComboBox, QSpinBox as QtSpinBox,
    QTextEdit as QtTextEdit, QFrame, QStackedWidget, QSizePolicy
)
from PySide6.QtGui import QColor
from dao import validar_usuario, establecer_usuario_actual, CategoriaDAO, ProveedorDAO, ProductoDAO, MovimientoDAO
from comunicacion import ClienteNotificaciones, enviar_mensaje
from servicio_divisas import MONEDAS

# QFluentWidgets aporta controles visuales listos para usar. Si no está instalado,
# la aplicación conserva compatibilidad con los controles nativos de PySide6.
try:
    from qfluentwidgets import (
        PushButton, PrimaryPushButton, CardWidget,
        Theme, setTheme, setThemeColor
    )
    FLUENT_WIDGETS_AVAILABLE = True
except ImportError:
    PushButton = QtPushButton
    PrimaryPushButton = QtPushButton
    CardWidget = QFrame
    Theme = None
    setTheme = None
    setThemeColor = None
    FLUENT_WIDGETS_AVAILABLE = False

# Conservamos controles nativos para entradas y listas: su API es compatible
# con el código existente (por ejemplo QLineEdit("texto") y addItem(texto, dato)).
# QFluentWidgets se utiliza en botones y tarjetas, donde no rompe esa API.
QLineEdit = QtLineEdit
QPushButton = PushButton
QComboBox = QtComboBox
EditableComboBox = QtComboBox
QSpinBox = QtSpinBox
QTextEdit = QtTextEdit

def informar(parent, texto, titulo="Sistema de inventario"):
    """Aviso general o mensaje de validación."""
    QMessageBox.information(parent, titulo, texto)

def mostrar_exito(parent, texto):
    """Confirma una operación únicamente después de recibir respuesta exitosa de la API."""
    QMessageBox.information(parent, "Operación exitosa", "✓  " + texto)

def mostrar_error(parent, texto):
    """Informa que la operación no pudo completarse."""
    QMessageBox.critical(parent, "No se pudo completar la operación", "✕  " + texto)
