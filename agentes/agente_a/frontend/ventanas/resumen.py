from PyQt6.QtCore import Qt, QRectF, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen, QFontMetrics
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget, QPushButton
from ..estilo import etiqueta, tarjeta
from comun.tema_nexoobra import icono, AZUL, TURQUESA, BARRA_PENDIENTE, NARANJA, leyenda_gantt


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
        detalles = [f"{c[0]} · {c[1]}: {atraso} días de atraso real o previsto" for c, _, _, _, _, atraso in filas if atraso]
        self.setToolTip("Naranja = días adicionales de atraso real o previsto.\n" + "\n".join(detalles))
        self.setMinimumHeight(max(160, 45 + 34 * len(filas)))
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        width = self.width()
        if not self.filas or self.total <= 0:
            p.fillRect(self.rect(), QColor("#242A31"))
            p.setPen(QColor("#C5CED8"))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                       "Sin planificación recibida")
            return
        alto = 36
        fila_h = 34
        izq = max(142, min(205, int(width * .27)))
        largo = max(1, width - izq)
        alto_tabla = alto + len(self.filas) * fila_h
        p.fillRect(QRectF(0, 0, width, alto), QColor("#242A31"))
        p.setPen(QColor("#F5F7FA"))
        p.drawText(QRectF(12, 0, izq-16, alto), Qt.AlignmentFlag.AlignVCenter, "Etapa")
        # Ticks adapt to duration: day ranges if short, week ranges if longer.
        segmentos = min(6, max(1, largo // 80), max(1, self.total))
        for i in range(segmentos):
            comienzo = i * self.total // segmentos + 1
            fin = (i + 1) * self.total // segmentos
            x = izq + largo * (comienzo-1)/self.total
            fin_x = izq + largo * fin/self.total
            texto = f"Día {comienzo}" if comienzo == fin else f"Días {comienzo}–{fin}"
            p.setPen(QColor("#F5F7FA"))
            p.drawText(QRectF(x, 0, fin_x-x, alto), Qt.AlignmentFlag.AlignCenter, texto)
            p.setPen(QPen(QColor("#46505A"), 1))
            p.drawLine(int(x), alto, int(x), alto_tabla)
        for i, (columnas, nota, inicio, dias, avance, atraso) in enumerate(self.filas):
            y = alto+i*fila_h
            p.setPen(QPen(QColor("#46505A"), 1))
            p.drawLine(0, y, width, y)
            p.setPen(QColor("#F5F7FA"))
            label = f"{columnas[0]} · {columnas[1]}"
            label = QFontMetrics(p.font()).elidedText(label, Qt.TextElideMode.ElideRight, izq-20)
            p.drawText(QRectF(12,y,izq-20,fila_h), Qt.AlignmentFlag.AlignVCenter, label)
            x = izq + largo*(inicio-1)/self.total
            w = largo*dias/self.total
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(BARRA_PENDIENTE))
            p.drawRoundedRect(QRectF(x,y+10,max(1,w),14),5,5)
            if avance:
                p.setBrush(QColor(TURQUESA))
                p.drawRoundedRect(QRectF(x,y+10,w*avance/100,14),5,5)
            if atraso:
                p.setBrush(QColor(NARANJA))
                p.drawRoundedRect(QRectF(x+w,y+10,largo*atraso/self.total,14),5,5)
        p.setPen(QPen(QColor("#46505A"), 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(0,0,width-1,alto_tabla)


class ResumenObra(QWidget):
    abrir_riesgos = pyqtSignal()
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        columnas = QHBoxLayout()
        columnas.setSpacing(14)
        layout.addLayout(columnas)
        izquierda = QVBoxLayout()
        columnas.addLayout(izquierda, 7)
        gantt, gl = tarjeta()
        fila = QHBoxLayout()
        simbolo = QLabel(); simbolo.setPixmap(icono("gantt",AZUL).pixmap(26,26)); fila.addWidget(simbolo)
        titulo = etiqueta("Carta Gantt · Resumen", "tituloTarjeta")
        titulo.setWordWrap(True)
        fila.addWidget(titulo)
        fila.addStretch()
        self.estado = etiqueta("Esperando planificación", "pista")
        fila.addWidget(self.estado)
        gl.addLayout(fila)
        self.cronograma = Cronograma()
        gl.addWidget(self.cronograma)
        gl.addWidget(leyenda_gantt())
        self.atraso_total=etiqueta("","pista")
        self.atraso_total.setStyleSheet("color:#FFA54F;font-weight:bold")
        gl.addWidget(self.atraso_total)
        gl.addWidget(etiqueta("Sin duración estimada se reserva 1 día.", "pista"))
        izquierda.addWidget(gantt)
        riesgo, rl=tarjeta()
        rl.addWidget(etiqueta("Riesgos de dotación","tituloTarjeta"))
        self.estado_riesgo=etiqueta("Sin reportes de dotación confirmados","pista")
        rl.addWidget(self.estado_riesgo)
        boton=QPushButton("Revisar riesgos");boton.clicked.connect(self.abrir_riesgos.emit)
        boton.setStyleSheet("QPushButton {background:#33E2CA;color:#071B29;border-radius:7px;padding:10px 14px} QPushButton:hover {background:#55A9FF} QPushButton:disabled {background:#39424B;color:#A1ABB5}")
        rl.addWidget(boton);izquierda.addWidget(riesgo)
        izquierda.addStretch()
        self.informes = {}
        tarjetas = QVBoxLayout()
        tarjetas.setSpacing(14)
        for rol, nombre, tipo in (("B","Avance","avance"),("C","Costos","costos"),("D","Seguridad","prevencion")):
            card, interior = tarjeta(18)
            encabezado = QHBoxLayout()
            simbolo = QLabel(); simbolo.setPixmap(icono(tipo,TURQUESA if rol=="C" else AZUL).pixmap(26,26))
            encabezado.addWidget(simbolo); encabezado.addWidget(etiqueta(nombre,"tituloTarjeta"),1)
            interior.addLayout(encabezado)
            fondo = QFrame()
            fondo.setObjectName("informeFondo")
            fondo.setMinimumHeight(76)
            inner = QVBoxLayout(fondo)
            self.informes[rol] = etiqueta("Sin informes", "informe", Qt.AlignmentFlag.AlignCenter)
            inner.addWidget(self.informes[rol],1)
            interior.addWidget(fondo,1)
            tarjetas.addWidget(card,1)
        tarjetas.addStretch()
        columnas.addLayout(tarjetas,3)
        layout.addStretch()

    def mostrar_riesgos(self,filas):
        activos=sum(r["nivel"] in ("CRÍTICO","ALTO","REVISAR") for r in filas)
        criticos=sum(r["nivel"]=="CRÍTICO" for r in filas)
        self.estado_riesgo.setText(f"{activos} alertas · {criticos} críticas · {len(filas)} etapas reportadas" if filas else "Sin reportes de dotación confirmados")
        self.estado_riesgo.setStyleSheet("color:#FF8782" if criticos else "color:#FFB46A" if activos else "")

    def mostrar_gantt(self, titulo, filas, total):
        avance = sum(fila[4] for fila in filas) / len(filas) if filas else 0
        self.estado.setText(f"{len(filas)} etapas · {total} días · Avance medio {avance:.1f}%" if filas else "Sin etapas activas")
        demora=sum(fila[5] for fila in filas)
        self.atraso_total.setText(f"Extensión del cronograma por atrasos: {demora} días" if demora else "Sin días de atraso registrados o previstos")
        self.cronograma.mostrar(filas, total)

    def mostrar_informe(self, rol, texto):
        if rol in self.informes:
            self.informes[rol].setText(texto)
