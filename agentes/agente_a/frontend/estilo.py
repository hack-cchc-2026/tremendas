from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout


def etiqueta(texto, nombre="", alineacion=None):
    widget = QLabel(texto)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setWordWrap(True)
    widget.setObjectName(nombre)
    if alineacion is not None:
        widget.setAlignment(alineacion)
    return widget


def tarjeta(margen=20):
    panel = QFrame()
    panel.setObjectName("tarjeta")
    layout = QVBoxLayout(panel)
    layout.setContentsMargins(margen, margen, margen, margen)
    layout.setSpacing(12)
    return panel, layout


ESTILO = """
QWidget {font: 10pt 'Segoe UI'; color:#102e43; background:#eaf2f5}
QLabel {background:transparent}
QFrame#cabecera {background:white; border-bottom:1px solid #d3e0e7}
QLabel#avatar {background:#087e79; color:white; font-size:17pt; font-weight:bold; border-radius:20px}
QLabel#perfil {font-weight:bold; font-size:11pt}
QLabel#subperfil {color:#60727f; font-size:10pt}
QFrame#menu {background:#102e43}
QLabel#tituloMenu {color:white; font-size:15pt; font-weight:bold}
QPushButton#menuBoton {background:#f9fbfc; color:#102e43; border:1px solid #c8d8df;
    border-radius:8px; padding:9px 12px; text-align:left; font-size:11pt; font-weight:bold}
QPushButton#menuBoton:hover {background:#d8eeeb}
QPushButton#menuBoton[activo="true"] {background:#087e79; color:white; border-color:#087e79}
QPushButton#menuBoton:disabled {background:#365363; color:#adbdc6; border-color:#365363}
QLabel#titulo {font-size:27pt; font-weight:bold; color:#102e43}
QLabel#subtitulo {font-size:11pt; color:#60727f}
QLabel#tituloTarjeta {font-size:17pt; font-weight:bold}
QFrame#tarjeta {background:#fff; border:1px solid #cbdbe3; border-radius:12px}
QFrame#informeFondo {background:#edf3f5; border-radius:9px}
QLabel#informe {font-size:13pt; color:#475c69; font-weight:bold}
QLabel#pista {color:#647985; font-size:10pt}
QLabel#campo {font-weight:bold; color:#304d5e}
QLabel#aviso {background:#fff0d6; color:#785018; padding:9px; border-radius:8px}
QComboBox,QLineEdit,QPlainTextEdit,QTextEdit {background:white; color:#102e43;
    border:1px solid #c4d4dc; border-radius:7px; padding:9px}
QComboBox:focus,QLineEdit:focus,QPlainTextEdit:focus {border:1px solid #087e79}
QPushButton {background:#087e79; color:white; border:0; padding:10px 14px;
    border-radius:7px; font-weight:bold}
QPushButton:hover {background:#096963}
QPushButton:disabled {background:#93a8ad; color:white}
QHeaderView::section {background:#e7eef1; color:#173449; padding:8px;
    border:0; border-bottom:1px solid #c5d4dc; font-weight:bold}
QTableWidget {background:#fff; gridline-color:#dce5e9; border:1px solid #c5d4dc;
    selection-background-color:#087e79; selection-color:white}
QScrollArea {background:transparent; border:none}
"""
