"""Navegación de escritorio; los agentes conservan sus propias acciones."""
from PyQt6.QtCore import QSize, Qt
from PyQt6.QtWidgets import QFrame, QLabel, QPushButton, QScrollArea, QVBoxLayout
from comun.tema_nexoobra import marca, icono, TURQUESA, AZUL


class MenuLateral(QScrollArea):
    def __init__(self, titulo, parent=None):
        super().__init__(parent)
        self.setFixedWidth(272)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setObjectName("menuScroll")
        panel = QFrame()
        panel.setObjectName("menu")
        self.setWidget(panel)
        self.caja = QVBoxLayout(panel)
        self.caja.setContentsMargins(16, 22, 16, 22)
        self.caja.setSpacing(10)
        self.caja.addWidget(marca())
        self.caja.addSpacing(20)
        encabezado = QLabel(titulo)
        encabezado.setObjectName("tituloMenu")
        encabezado.setWordWrap(True)
        self.caja.addWidget(encabezado)
        self.caja.addSpacing(10)
        self.caja.addStretch()
        self.botones = {}
        self.iconos = {}

    def agregar(self, clave, texto, tipo, boton=None):
        if boton is None:
            boton = QPushButton()
        boton.setText(texto)
        boton.setObjectName("menuBoton")
        boton.setMinimumHeight(44)
        boton.setCursor(Qt.CursorShape.PointingHandCursor)
        color = TURQUESA if len(self.botones) % 2 == 0 else AZUL
        boton.setIcon(icono(tipo, color))
        boton.setIconSize(QSize(23, 23))
        self.caja.insertWidget(self.caja.count()-1, boton)
        self.botones[clave] = boton
        self.iconos[clave] = (tipo, color)
        return boton

    def activar(self, clave):
        for nombre, boton in self.botones.items():
            activo = nombre == clave
            boton.setProperty("activo", activo)
            tipo, color = self.iconos[nombre]
            boton.setIcon(icono(tipo, "#071B29" if activo else color))
            boton.style().unpolish(boton)
            boton.style().polish(boton)
