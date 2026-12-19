from PyQt6.QtWidgets import QWidget, QStackedWidget, QVBoxLayout, QHBoxLayout
from .estilo import ESTILO, etiqueta, boton
from .ventanas.inicio import InicioSesion
from .ventanas.menu import MenuObrero
from .ventanas.marcacion import Marcacion
from .ventanas.asistencia import Asistencia
from .ventanas.categorias import Categorias
from .ventanas.formulario import FormularioReporte
from .ventanas.revision import RevisionReporte
from .ventanas.voz import Voz


class VentanaE(QWidget):
    def __init__(self, ident):
        super().__init__()
        self.id = ident
        self.setWindowTitle("Tremendas | " + ident + " · Terreno")
        self.resize(454, 700)
        self.setMinimumWidth(380)
        self.setStyleSheet(ESTILO)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)
        encabezado = QHBoxLayout()
        marca = etiqueta("TREMENDAS", "marca")
        marca.setWordWrap(False)
        encabezado.addWidget(marca)
        encabezado.addStretch()
        encabezado.addWidget(etiqueta("Terreno  /  " + ident, "perfil"))
        layout.addLayout(encabezado)
        self.volver = boton("Volver", None, "enlace")
        self.volver.setStyleSheet("text-align:left")
        layout.addWidget(self.volver)
        self.pila = QStackedWidget()
        layout.addWidget(self.pila, 1)
        self.vistas = {
            "voz": Voz(), "inicio": InicioSesion(ident), "menu": MenuObrero(),
            "entrada": Marcacion("entrada"), "salida": Marcacion("salida"),
            "asistencia": Asistencia(), "categorias": Categorias(),
            "formulario": FormularioReporte(), "revision": RevisionReporte()
        }
        for vista in self.vistas.values():
            self.pila.addWidget(vista)
        self.aviso = etiqueta("", "aviso")
        layout.addWidget(self.aviso)
        layout.addWidget(etiqueta("DEMO LOCAL    /    Sin envío de datos", "pie"))

    def mostrar_vista(self, nombre, volver):
        self.aviso.hide()
        self.volver.setVisible(volver)
        self.pila.setCurrentWidget(self.vistas[nombre])

    def mostrar_aviso(self, texto):
        self.aviso.setText(texto)
        self.aviso.show()

    def mostrar_hora(self, nombre, texto):
        self.vistas[nombre].hora.setText(texto)

    def limpiar(self):
        self.vistas["inicio"].clave.clear()
        self.vistas["formulario"].descripcion.clear()
        self.vistas["formulario"].etapa.setValue(1)
        self.vistas["revision"].mostrar_datos("", "")
