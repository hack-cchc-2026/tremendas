"""Identidad visual; no depende del backend ni del servidor."""
from pathlib import Path
from PyQt6.QtCore import Qt, QSize, QRectF
from PyQt6.QtGui import QColor, QFontDatabase, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QLabel, QHBoxLayout, QWidget

FONDO = "#101216"
PANEL = "#242A31"
TURQUESA = "#33E2CA"
AZUL = "#55A9FF"
TEXTO = "#F5F7FA"
BORDE = "#46505A"
TARJETA = "#1B222A"
BARRA_PENDIENTE = "#4D8580"
NARANJA = "#FFA54F"
ERROR = "#FF8782"

def cargar_fuentes():
    for p in Path(__file__).with_name("recursos").glob("*.ttf"):
        QFontDatabase.addApplicationFont(str(p))

def icono(tipo, color=TURQUESA, tam=28):
    pix = QPixmap(tam, tam)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(tam/24, tam/24)
    p.setPen(QPen(QColor(color),1.7,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap,Qt.PenJoinStyle.RoundJoin))
    def line(x,y,a,b): p.drawLine(x,y,a,b)
    def rect(x,y,w,h): p.drawRoundedRect(QRectF(x,y,w,h),1.5,1.5)
    def ellipse(x,y,w,h): p.drawEllipse(QRectF(x,y,w,h))
    if tipo == "marca":
        for c,izquierda in [(AZUL,True),(TURQUESA,False)]:
            p.setPen(QPen(QColor(c),3.2,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap))
            path=QPainterPath();path.moveTo(12,12)
            if izquierda:
                path.cubicTo(9,7,7,5.8,4.5,7)
                path.cubicTo(-.1,9,1.1,16.8,5.9,17)
                path.cubicTo(8.9,17,10.2,14,12,12)
            else:
                path.cubicTo(15,7,17,5.8,19.5,7)
                path.cubicTo(24.1,9,22.9,16.8,18.1,17)
                path.cubicTo(15.1,17,13.8,14,12,12)
            p.drawPath(path)
    elif tipo == "inicio":
        line(3,11,12,3);line(12,3,21,11);line(5,10,5,21);line(19,10,19,21);line(5,21,19,21)
    elif tipo == "plan":
        rect(3,5,18,16);line(3,10,21,10);line(8,2,8,7);line(16,2,16,7)
        for y in (13,17):
            for x in (7,12,17): p.drawPoint(x,y)
    elif tipo == "gantt":
        for y,x,l in [(5,3,8),(12,8,12),(19,13,8)]:
            line(x,y,x+l,y)
    elif tipo == "costos":
        ellipse(3,3,12,5);line(3,6,3,17);line(15,6,15,17);p.drawArc(3,13,12,7,180*16,180*16)
        ellipse(13,9,8,4);line(21,11,21,19);p.drawArc(13,15,8,7,180*16,180*16)
    elif tipo == "prevencion":
        path=QPainterPath();path.moveTo(12,2);path.lineTo(21,6);path.lineTo(20,14);path.quadTo(18,20,12,22);path.quadTo(4,18,3,6);path.closeSubpath();p.drawPath(path)
        line(8,12,11,15);line(11,15,16,9)
    elif tipo == "personas":
        ellipse(9,3,6,6);ellipse(2,7,5,5);ellipse(17,7,5,5);p.drawArc(6,10,12,13,0,180*16);p.drawArc(1,13,8,8,40*16,140*16);p.drawArc(15,13,8,8,0,140*16)
    elif tipo == "ambiental":
        ellipse(9,2,6,6);ellipse(2,14,6,6);ellipse(16,14,6,6);line(10,8,6,14);line(14,8,18,14);line(8,17,16,17)
    elif tipo == "avance":
        rect(3,12,4,9);rect(10,8,4,13);rect(17,3,4,18)
    else:
        line(2,4,22,12);line(22,12,2,20);line(2,20,7,12);line(7,12,2,4);line(7,12,22,12)
    p.end()
    return QIcon(pix)

def marca(compacta=False):
    w=QWidget(); w.setObjectName("marcaContenedor"); lay=QHBoxLayout(w);lay.setContentsMargins(0,0,0,0);lay.setSpacing(8)
    tam=32 if compacta else 44
    l=QLabel(); l.setPixmap(icono("marca",tam=tam).pixmap(QSize(tam,tam)));lay.addWidget(l)
    t=QLabel("NexoObra");t.setObjectName("marcaNexo")
    if compacta:t.setStyleSheet("font-size:17pt; font-weight:bold")
    lay.addWidget(t);lay.addStretch()
    return w


# Tema compartido: mismos colores y Poppins del panel Dirección de obra.
ESTILO_BASE = """
QWidget, QDialog {background:#101216;color:#F5F7FA;font:10pt 'Poppins'}
QLabel {background:transparent}
QWidget#marcaContenedor {background:transparent}
QFrame#header {background:#171D24;border-bottom:1px solid #46505A}
QScrollArea#menuScroll,QFrame#menu {background:#171D24;border:none}
QWidget#perfilUsuario {background:transparent}
QLabel#avatar {background:#33E2CA;color:#071B29;font-size:16pt;font-weight:bold;border-radius:20px}
QLabel#cargoUsuario {color:#F5F7FA;font-size:11pt;font-weight:bold}
QLabel#nombrePerfil {color:#C5CED8;font-size:10pt}
QLabel#tituloMenu {color:#F5F7FA;font-size:14pt;font-weight:bold}
QPushButton#menuBoton {background:#242A31;color:#F5F7FA;border:1px solid #46505A;
    border-radius:8px;padding:9px 12px;text-align:left;font-size:10pt;font-weight:400}
QPushButton#menuBoton:hover {background:#34434E;border-color:#55A9FF}
QPushButton#menuBoton[activo="true"] {background:#33E2CA;color:#071B29;border-color:#33E2CA}
QPushButton#menuBoton:disabled {background:#20262D;color:#8C97A3;border-color:#39424B}
QLabel#marcaNexo {font-size:24pt;font-weight:bold;color:#F5F7FA}
QLabel#marca {color:#33E2CA;font-weight:bold}
QLabel#titulo {font-size:23pt;font-weight:bold;color:#F5F7FA}
QLabel#h,QLabel#tituloTarjeta {font-size:15pt;font-weight:bold}
QLabel#suave,QLabel#pista,QLabel#subtitulo {color:#C5CED8;font-size:9pt}
QLabel#dato,QLabel#destacado {color:#33E2CA;font-size:13pt;font-weight:bold}
QLabel#aviso,QLabel#alerta,QLabel#demo {background:#4E331B;color:#FFD9A4;padding:9px;border-radius:8px}
QFrame#card,QFrame#tarjeta {background:#1B222A;border:1px solid #46505A;border-radius:12px}
QFrame#card QLabel,QFrame#tarjeta QLabel {background:transparent}
QGroupBox {background:#1B222A;border:1px solid #46505A;border-radius:10px;margin-top:14px;padding:14px 10px 10px}
QGroupBox::title {subcontrol-origin:margin;left:14px;padding:0 6px;color:#F5F7FA;font-weight:bold}
QLineEdit,QSpinBox,QDoubleSpinBox,QComboBox,QDateEdit,QTimeEdit,QDateTimeEdit,QPlainTextEdit,QTextEdit {
    background:#242A31;color:#F5F7FA;border:1px solid #596675;border-radius:7px;padding:7px;
    selection-background-color:#33E2CA;selection-color:#071B29}
QComboBox QAbstractItemView,QListWidget,QCalendarWidget QAbstractItemView {
    background:#242A31;color:#F5F7FA;selection-background-color:#33E2CA;selection-color:#071B29}
QLineEdit:focus,QSpinBox:focus,QDoubleSpinBox:focus,QComboBox:focus,QDateEdit:focus,QPlainTextEdit:focus {border:1px solid #33E2CA}
QPushButton {background:#33E2CA;color:#071B29;border:1px solid #33E2CA;border-radius:7px;padding:10px 14px;font-weight:500}
QPushButton:hover {background:#55A9FF;border-color:#55A9FF}
QPushButton:disabled {background:#39424B;color:#A1ABB5;border-color:#39424B}
QHeaderView::section {background:#242A31;color:#F5F7FA;padding:8px;border:0;border-bottom:1px solid #46505A;font-weight:bold}
QTableWidget {background:#171D24;alternate-background-color:#1B222A;gridline-color:#46505A;
    border:1px solid #46505A;selection-background-color:#33E2CA;selection-color:#071B29}
QTableCornerButton::section {background:#242A31;border:1px solid #46505A}
QTabWidget::pane {border:1px solid #46505A}
QTabBar::tab {background:#242A31;padding:10px;color:#C5CED8}
QTabBar::tab:selected {color:#33E2CA;border-bottom:2px solid #33E2CA}
QProgressBar {background:#242A31;border:0;border-radius:5px;text-align:center}
QProgressBar::chunk {background:#33E2CA;border-radius:5px}
QScrollArea {background:transparent;border:none}
QScrollBar:vertical {background:#171D24;width:12px;margin:0}
QScrollBar::handle:vertical {background:#596675;min-height:25px;border-radius:5px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0}
QScrollBar:horizontal {background:#171D24;height:12px;margin:0}
QScrollBar::handle:horizontal {background:#596675;min-width:25px;border-radius:5px}
QScrollBar::add-line:horizontal,QScrollBar::sub-line:horizontal {width:0}
QToolTip {background:#242A31;color:#F5F7FA;border:1px solid #46505A}
QCalendarWidget QToolButton {background:#242A31;color:#F5F7FA}
QCheckBox {color:#F5F7FA;spacing:8px}
"""

def leyenda_gantt():
    """Misma leyenda en resumen, carta detallada, reprogramación y supervisión."""
    from PyQt6.QtWidgets import QVBoxLayout
    box=QWidget()
    l=QVBoxLayout(box);l.setContentsMargins(0,3,0,3);l.setSpacing(5)
    fila=QHBoxLayout();fila.setContentsMargins(0,0,0,0)
    for color, nombre in ((TURQUESA,"Turquesa · Avance ejecutado"),(BARRA_PENDIENTE,"Verde azulado · Pendiente"),(NARANJA,"Naranja · Atraso")):
        sw=QLabel();sw.setFixedSize(16,12);sw.setStyleSheet("background:"+color+";border-radius:3px")
        label=QLabel(nombre);label.setWordWrap(True);label.setStyleSheet("color:#F5F7FA;font-size:9pt")
        fila.addWidget(sw);fila.addWidget(label,1)
    l.addLayout(fila)
    explica=QLabel("Naranja = días adicionales de atraso real o previsto (el mayor de ambos). Se suman al plazo base y pueden desplazar las etapas siguientes.")
    explica.setWordWrap(True);explica.setStyleSheet("color:"+NARANJA+";font-size:9pt;font-weight:bold")
    l.addWidget(explica)
    return box
