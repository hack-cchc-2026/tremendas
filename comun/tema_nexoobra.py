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
    elif tipo == "usuario":
        ellipse(8,3,8,8)
        p.drawArc(4,11,16,14,0,180*16)
    elif tipo == "ojo":
        path=QPainterPath();path.moveTo(2,12);path.quadTo(12,0,22,12);path.quadTo(12,24,2,12);p.drawPath(path)
        ellipse(9,9,6,6)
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

def marca():
    w=QWidget(); w.setObjectName("marcaContenedor"); lay=QHBoxLayout(w);lay.setContentsMargins(0,0,0,0);lay.setSpacing(8)
    l=QLabel(); l.setPixmap(icono("marca",tam=44).pixmap(QSize(44,44)));lay.addWidget(l)
    t=QLabel("NexoObra");t.setObjectName("marcaNexo");lay.addWidget(t);lay.addStretch()
    return w
