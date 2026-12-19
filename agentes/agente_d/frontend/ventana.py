from .ventanas.informes import InformesSeguridad
from PyQt6.QtCore import pyqtSignal, QSignalBlocker
from comun.ventana import Ventana


class VentanaD(Ventana):
    titulo = "Seguridad laboral"
    seccion = "Evaluación del incidente"
    accion = "Comunicar evaluación"

    def __init__(self, ident):
        super().__init__(ident)
        self.informes = InformesSeguridad(self)
        self.pila.addWidget(self.informes)
        self.b_informes.clicked.connect(self.pedir_informes)

    def crear_panel(self):
        self.reportes = self.opciones("Reporte", ["Registro manual"])
        self.fase = self.etapa()
        self.gravedad = self.opciones("Gravedad", ["Por evaluar", "Leve", "Moderada", "Grave"])
        self.costo = self.numero("Costo estimado", unidad=" CLP")
        self.fase.valueChanged.connect(self.emitir_evaluacion)
        self.gravedad.currentTextChanged.connect(self.emitir_evaluacion)
        self.costo.valueChanged.connect(self.emitir_evaluacion)

    edicion = pyqtSignal(int, str, int)

    def emitir_evaluacion(self):
        self.edicion.emit(self.fase.value(), self.gravedad.currentText(), self.costo.value())

    def agregar_reporte(self, nombre, seleccionar):
        self.reportes.addItem(nombre)
        if seleccionar:
            self.reportes.setCurrentIndex(self.reportes.count() - 1)

    def mostrar_seleccion(self, etapa):
        with QSignalBlocker(self.fase), QSignalBlocker(self.gravedad), QSignalBlocker(self.costo):
            self.fase.setValue(etapa)
            self.gravedad.setCurrentIndex(0)
            self.costo.setValue(0)

    abrir_informes = pyqtSignal(str, str)

    def pedir_informes(self):
        self.abrir_informes.emit(self.informes.texto.toPlainText(), self.entrada.text())
