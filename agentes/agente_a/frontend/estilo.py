from PyQt6.QtCore import Qt
from comun.tema_nexoobra import cargar_fuentes, ESTILO_BASE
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


ESTILO = ESTILO_BASE + """
QWidget {font: 10pt 'Poppins'; color:#F5F7FA; background:#101216}
QLabel {background:transparent}
QFrame#cabecera {background:#171D24; border-bottom:1px solid #46505A}
QLabel#avatar {background:#33E2CA; color:#071B29; font-size:16pt; font-weight:bold; border-radius:20px}
QLabel#perfil {font-weight:bold; font-size:11pt}
QLabel#subperfil {color:#C5CED8; font-size:10pt}
QFrame#menu {background:#171D24}
QWidget#marcaContenedor {background:transparent}
QLabel#marcaNexo {font-size:24pt; font-weight:bold; color:#F5F7FA}
QLabel#tituloMenu {color:#F5F7FA; font-size:14pt; font-weight:bold}
QPushButton#menuBoton {background:#242A31; color:#F5F7FA; border:1px solid #46505A;
    border-radius:8px; padding:9px 12px; text-align:left; font-size:10pt; font-weight:400}
QPushButton#menuBoton:hover {background:#34434E; border-color:#55A9FF}
QPushButton#menuBoton[activo="true"] {background:#33E2CA; color:#071B29; border-color:#33E2CA}
QPushButton#menuBoton:disabled {background:#20262D; color:#8C97A3; border-color:#39424B}
QLabel#titulo {font-size:23pt; font-weight:bold;color:#F5F7FA}
QLabel#subtitulo,QLabel#pista {font-size:9pt;color:#C5CED8}
QLabel#tituloTarjeta {font-size:15pt; font-weight:bold}
QFrame#tarjeta {background:#1B222A; border:1px solid #46505A; border-radius:12px}
QFrame#tarjeta QWidget {background:transparent}
QFrame#informeFondo {background:#242A31; border:1px solid #46505A; border-radius:9px}
QLabel#informe {font-size:12pt;color:#F5F7FA}
QLabel#campo {font-weight:bold;color:#C5CED8}
QLabel#aviso {background:#4E331B;color:#FFD9A4;padding:9px;border-radius:8px}
QComboBox,QLineEdit,QPlainTextEdit,QTextEdit {background:#242A31;color:#F5F7FA;
    border:1px solid #596675;border-radius:7px;padding:9px}
QComboBox QAbstractItemView {background:#242A31;color:#F5F7FA;selection-background-color:#33E2CA;selection-color:#071B29}
QComboBox:focus,QLineEdit:focus,QPlainTextEdit:focus {border:1px solid #33E2CA}
QPushButton {background:#33E2CA;color:#071B29;border:0;padding:10px 14px;border-radius:7px;font-weight:400}
QPushButton:hover {background:#55A9FF}
QPushButton:disabled {background:#39424B;color:#A1ABB5}
QHeaderView::section {background:#242A31;color:#F5F7FA;padding:8px;border:0;border-bottom:1px solid #46505A;font-weight:bold}
QTableWidget {background:#171D24;gridline-color:#46505A;border:1px solid #46505A;
    selection-background-color:#33E2CA;selection-color:#071B29}
QScrollArea {background:transparent;border:none}
QToolTip {background:#242A31;color:#F5F7FA;border:1px solid #46505A}
"""
