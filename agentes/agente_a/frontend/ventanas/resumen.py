from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QColor, QPainter, QPen, QFontMetrics
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget
from ..estilo import etiqueta, tarjeta


class Cronograma(QWidget):
    """Dibuja las filas y sus tiempos recibidos; no calcula plazos de obra."""
    def __init__(self):
        super().__init__()
        self.filas = []
        self.total = 0
        self.setMinimumHeight(160)

    def mostrar(self, filas, total):
        self.filas = filas
        self.total = total
        self.setMinimumHeight(max(160, 45 + 34 * len(filas)))
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        width = self.width()
        if not self.filas or self.total <= 0:
            p.fillRect(self.rect(), QColor("#edf3f5"))
            p.setPen(QColor("#526b79"))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                       "Sin planificación recibida")
            return
        alto = 36
        fila_h = 34
        izq = max(142, min(205, int(width * .27)))
        largo = max(1, width - izq)
        alto_tabla = alto + len(self.filas) * fila_h
        p.fillRect(QRectF(0, 0, width, alto), QColor("#e4edf1"))
        p.setPen(QColor("#102e43"))
        p.drawText(QRectF(12, 0, izq-16, alto), Qt.AlignmentFlag.AlignVCenter, "Etapa")
        # Ticks adapt to duration: day ranges if short, week ranges if longer.
        segmentos = min(6, max(1, self.total))
        for i in range(segmentos):
            comienzo = i * self.total // segmentos + 1
            fin = (i + 1) * self.total // segmentos
            x = izq + largo * (comienzo-1)/self.total
            fin_x = izq + largo * fin/self.total
            texto = f"Día {comienzo}" if comienzo == fin else f"Días {comienzo}–{fin}"
            p.setPen(QColor("#102e43"))
            p.drawText(QRectF(x, 0, fin_x-x, alto), Qt.AlignmentFlag.AlignCenter, texto)
            p.setPen(QPen(QColor("#d1dfe6"), 1))
            p.drawLine(int(x), alto, int(x), alto_tabla)
        for i, (columnas, nota, inicio, dias, avance, atraso) in enumerate(self.filas):
            y = alto+i*fila_h
            p.setPen(QPen(QColor("#d1dfe6"), 1))
            p.drawLine(0, y, width, y)
            p.setPen(QColor("#173449"))
            label = f"{columnas[0]} · {columnas[1]}"
            label = QFontMetrics(p.font()).elidedText(label, Qt.TextElideMode.ElideRight, izq-20)
            p.drawText(QRectF(12,y,izq-20,fila_h), Qt.AlignmentFlag.AlignVCenter, label)
            x = izq + largo*(inicio-1)/self.total
            w = largo*dias/self.total
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#b9dcd9"))
            p.drawRoundedRect(QRectF(x,y+10,max(1,w),14),5,5)
            if avance:
                p.setBrush(QColor("#087e79"))
                p.drawRoundedRect(QRectF(x,y+10,w*avance/100,14),5,5)
            if atraso:
                p.setBrush(QColor("#d99147"))
                p.drawRoundedRect(QRectF(x+w,y+10,largo*atraso/self.total,14),5,5)
        p.setPen(QPen(QColor("#d1dfe6"), 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(0,0,width-1,alto_tabla)


class ResumenObra(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        layout.addWidget(etiqueta("Dirección de obra", "titulo"))
        gantt, gl = tarjeta()
        fila = QHBoxLayout()
        titulo = etiqueta("▤   Carta Gantt · Resumen", "tituloTarjeta")
        titulo.setWordWrap(False)
        fila.addWidget(titulo)
        fila.addStretch()
        self.estado = etiqueta("Esperando planificación", "pista")
        fila.addWidget(self.estado)
        gl.addLayout(fila)
        self.cronograma = Cronograma()
        gl.addWidget(self.cronograma)
        gl.addWidget(etiqueta("Verde oscuro: completado · Verde claro: pendiente · Naranja: atraso. Sin duración estimada se reserva 1 día.", "pista"))
        layout.addWidget(gantt)
        self.informes = {}
        tarjetas = QHBoxLayout()
        tarjetas.setSpacing(14)
        for rol, nombre, icono in (("B","Avance","▥"),("C","Costos","◉"),("D","Seguridad","◇")):
            card, interior = tarjeta(18)
            interior.addWidget(etiqueta(f"{icono}   {nombre}", "tituloTarjeta"))
            fondo = QFrame()
            fondo.setObjectName("informeFondo")
            fondo.setMinimumHeight(110)
            inner = QVBoxLayout(fondo)
            self.informes[rol] = etiqueta("Sin informes", "informe", Qt.AlignmentFlag.AlignCenter)
            inner.addWidget(self.informes[rol],1)
            interior.addWidget(fondo,1)
            tarjetas.addWidget(card,1)
        layout.addLayout(tarjetas)
        layout.addStretch()

    def mostrar_gantt(self, titulo, filas, total):
        self.estado.setText(f"{len(filas)} etapas · {total} días" if filas else "Sin etapas activas")
        self.cronograma.mostrar(filas, total)

    def mostrar_informe(self, rol, texto):
        if rol in self.informes:
            self.informes[rol].setText(texto)
