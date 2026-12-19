from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QLabel, QPushButton, QVBoxLayout, QWidget


def texto(valor, tipo=""):
    w = QLabel(valor)
    w.setTextFormat(Qt.TextFormat.PlainText)
    w.setObjectName(tipo)
    w.setWordWrap(True)
    return w


def boton(valor, estilo=""):
    w = QPushButton(valor)
    w.setObjectName(estilo)
    w.setCursor(Qt.CursorShape.PointingHandCursor)
    return w


def tarjeta():
    w = QFrame()
    w.setObjectName("card")
    l = QVBoxLayout(w)
    l.setContentsMargins(18, 16, 18, 16)
    l.setSpacing(10)
    return w, l


class Pagina(QWidget):
    def __init__(self, titulo, descripcion):
        super().__init__()
        self.caja = QVBoxLayout(self)
        self.caja.setContentsMargins(3, 3, 3, 3)
        self.caja.setSpacing(15)
        self.titulo = texto(titulo, "titulo")
        self.descripcion = texto(descripcion, "suave")
        self.caja.addWidget(self.titulo)
        self.caja.addWidget(self.descripcion)


ESTILO = """
QWidget { font:14px 'Segoe UI'; color:#143549; background:transparent }
QWidget#base { background:#edf3f6 }
QFrame#card, QFrame#header { background:white; border:1px solid #dae5eb; border-radius:14px }
QFrame#header { border-radius:0 }
QFrame#rail { background:#102e43 }
QLabel#marca { color:#91c8c8; font:bold 12px 'Segoe UI'; letter-spacing:1px }
QLabel#titulo { font:bold 26px 'Segoe UI' }
QLabel#h { font:bold 17px 'Segoe UI' }
QLabel#suave { color:#516c7e }
QLabel#numero, QLabel#demora { font:bold 26px 'Segoe UI'; color:#00766b }
QLabel#demora { color:#b55718 }
QLabel#badge { color:#006861; background:#e0f4ef; padding:7px 12px; border-radius:9px; font-weight:bold }
QLabel#demo { background:#fff2da; color:#8c4d0e; padding:10px; border-radius:8px }
QPushButton { background:white; border:1px solid #cbdce5; border-radius:9px; padding:10px 14px; font-weight:bold }
QPushButton:hover { background:#e7f7f4; border-color:#50aa9f }
QPushButton#primario { background:#00776e; border-color:#00776e; color:white }
QPushButton#primario:hover { background:#005c55 }
QPushButton#nav { background:transparent; border:none; color:#d6e5ec; text-align:left; padding:11px 15px; font:15px 'Segoe UI' }
QPushButton#nav:hover { background:#20475d }
QPushButton#nav:checked { background:#087970; color:white; font-weight:bold }
QPushButton:disabled,QPushButton#primario:disabled { background:#e4ebef; color:#70828c; border-color:#e4ebef }
QPushButton#nav:disabled { color:#8fa7b6; background:transparent }
QLineEdit,QSpinBox,QComboBox,QPlainTextEdit,QListWidget,QTableWidget { background:white; border:1px solid #cbdbe4; padding:9px; border-radius:8px; selection-background-color:#087970; selection-color:white }
QSpinBox { font:bold 16px 'Segoe UI'; padding-right:22px }
QSpinBox:disabled { color:#627e8b; background:#edf3f6 }
QLineEdit:focus,QSpinBox:focus,QPlainTextEdit:focus { border-color:#00776e }
QProgressBar { border:0; background:#e4eff1; border-radius:5px }
QProgressBar::chunk { background:#09877c; border-radius:5px }
QScrollArea,QTabWidget::pane { border:0 }
QTabBar::tab,QHeaderView::section { background:#e2edf1; padding:12px; border:0; font-weight:bold }
QTabBar::tab:selected { background:white; color:#00776e; border-bottom:3px solid #00776e }
QTableWidget { alternate-background-color:#f2f7f8 }
"""
