from PyQt6.QtCore import QSize, pyqtSignal
from PyQt6.QtWidgets import QGridLayout
from ..estilo import Vista, etiqueta, boton, icono


class Categorias(Vista):
    voz = pyqtSignal()
    elegir = pyqtSignal(str)

    def __init__(self):
        super().__init__("¿Qué pasó?")
        grilla = QGridLayout()
        grilla.setSpacing(10)
        opciones = [("Accidente", "#ae3037", "#fff1ef"), ("Incidente", "#9f530c", "#fff4e7"),
                    ("Riesgo", "#846009", "#fff8de"), ("Materiales", "#255d95", "#ebf4ff"),
                    ("Avance", "#006651", "#e3f6ec"), ("Otro", "#59518b", "#f1effc")]
        for i, (nombre, color, fondo) in enumerate(opciones):
            b = boton(nombre, lambda _, n=nombre: self.elegir.emit(n))
            b.setMinimumHeight(78)
            b.setIcon(icono(nombre, color))
            b.setIconSize(QSize(28, 28))
            b.setStyleSheet(f"QPushButton {{color:{color};background:{fondo};border:1px solid {fondo};}}"
                            f"QPushButton:hover,QPushButton:focus {{border:2px solid {color};}}")
            grilla.addWidget(b, i // 2, i % 2)
        self.columna.addLayout(grilla)
        self.agregar(boton("Reportar por voz", lambda: self.voz.emit(), "voz"))
        self.agregar(etiqueta("La demostración no envía alertas ni solicita ayuda.", "nota"))
        self.columna.addStretch()
