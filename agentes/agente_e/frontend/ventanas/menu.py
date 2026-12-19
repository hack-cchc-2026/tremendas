from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout
from ..estilo import Vista, etiqueta, boton


class MenuObrero(Vista):
    navegar = pyqtSignal(str)

    def __init__(self):
        super().__init__("Mi jornada")
        self.resumen = etiqueta("", "dato")
        self.agregar(self.resumen)
        fila = QHBoxLayout()
        self.entrada = boton("Entrada", lambda: self.navegar.emit("entrada"))
        self.salida = boton("Salida", lambda: self.navegar.emit("salida"))
        for b in (self.entrada, self.salida):
            b.setMinimumHeight(78)
            fila.addWidget(b)
        self.columna.addLayout(fila)
        self.agregar(boton("Consultar asistencia y atrasos", lambda: self.navegar.emit("asistencia")),
                     boton("Reportar algo", lambda: self.navegar.emit("categorias"), "principal"),
                     boton("Reportar por voz", lambda: self.navegar.emit("voz"), "voz"))
        self.columna.addStretch()
        self.agregar(boton("Cerrar sesión", lambda: self.navegar.emit("inicio"), "enlace"))
    def mostrar_jornada(self, texto, entrada, salida):
        self.entrada.setEnabled(entrada)
        self.salida.setEnabled(salida)
        self.resumen.setText(texto)
