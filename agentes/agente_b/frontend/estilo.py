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


from comun.tema_nexoobra import ESTILO_BASE

ESTILO = ESTILO_BASE + """
QWidget#base {background:#101216}
QFrame#header {background:#171D24;border-bottom:1px solid #46505A}
QFrame#rail {background:#171D24}
QLabel#marca {color:#C5CED8;font-size:9pt;font-weight:bold}
QLabel#numero,QLabel#demora {font-size:23pt;font-weight:bold;color:#33E2CA}
QLabel#demora {color:#FFA54F}
QLabel#badge {background:#203B3D;color:#33E2CA;border-radius:8px;padding:7px 12px;font-weight:bold}
QPushButton {background:#242A31;color:#F5F7FA;border:1px solid #46505A}
QPushButton:hover {background:#34434E;border-color:#55A9FF}
QPushButton#primario,QPushButton#nav:checked {background:#33E2CA;color:#071B29;border-color:#33E2CA}
QPushButton#primario:hover {background:#55A9FF;border-color:#55A9FF}
QPushButton#nav {text-align:left;padding:11px 15px;font-weight:400}
QPushButton#nav:disabled,QPushButton:disabled,QPushButton#primario:disabled {background:#20262D;color:#8C97A3;border-color:#39424B}
"""
