from PyQt6.QtCore import Qt
from comun.inicio import formato_celular
from comun.tema_nexoobra import cargar_fuentes, marca
from comun.perfil_usuario import PerfilUsuario
from PyQt6.QtWidgets import QScrollArea, QSizePolicy, QWidget, QStackedWidget, QVBoxLayout, QHBoxLayout
from .estilo import ESTILO, etiqueta, boton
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
        cargar_fuentes()
        self.id = ident
        self.setWindowTitle("NexoObra | " + ident + " · Terreno")
        formato_celular(self)
        self.setStyleSheet(ESTILO)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 16, 14, 16)
        layout.setSpacing(12)
        encabezado = QHBoxLayout()
        encabezado.addWidget(marca(compacta=True))
        encabezado.addStretch()
        self.perfil_usuario = PerfilUsuario("Terreno", ident, compacto=True)
        encabezado.addWidget(self.perfil_usuario)
        layout.addLayout(encabezado)
        self.volver = boton("Volver", None, "enlace")
        self.volver.setStyleSheet("text-align:left")
        layout.addWidget(self.volver)
        self.pila = QStackedWidget()
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        self.scroll.setWidget(self.pila)
        layout.addWidget(self.scroll, 1)
        self.vistas = {
            "voz": Voz(), "menu": MenuObrero(),
            "entrada": Marcacion("entrada"), "salida": Marcacion("salida"),
            "asistencia": Asistencia(), "categorias": Categorias(),
            "formulario": FormularioReporte(), "revision": RevisionReporte()
        }
        for vista in self.vistas.values():
            self.pila.addWidget(vista)
        self.aviso = etiqueta("", "aviso")
        layout.addWidget(self.aviso)
        self.pie = etiqueta("DEMO LOCAL    /    Sin envío de datos", "pie")
        layout.addWidget(self.pie)

    def mostrar_perfil(self, nombre):
        self.perfil_usuario.mostrar(nombre)

    def mostrar_vista(self, nombre, volver):
        self.aviso.hide()
        self.volver.setVisible(volver)
        for clave, pagina in self.vistas.items():
            politica = QSizePolicy.Policy.Preferred if clave == nombre else QSizePolicy.Policy.Ignored
            pagina.setSizePolicy(QSizePolicy.Policy.Ignored, politica)
        self.pila.setCurrentWidget(self.vistas[nombre])
        self.scroll.verticalScrollBar().setValue(0)

    def mostrar_aviso(self, texto):
        self.aviso.setText(texto)
        self.aviso.show()

    def mostrar_hora(self, nombre, texto):
        self.vistas[nombre].hora.setText(texto)

    def limpiar(self):
        self.vistas["formulario"].descripcion.clear()
        self.vistas["formulario"].etapa.setValue(1)
        self.vistas["revision"].mostrar_datos("", "")
