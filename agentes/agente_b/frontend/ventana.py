from .ventanas.planificacion import MetasActividad
from .ventanas.informes import InformesActividad
from PyQt6.QtCore import pyqtSignal, QSignalBlocker
from comun.ventana import Ventana


class VentanaB(Ventana):
    titulo = "Control de etapa"
    seccion = "Estado del proceso"
    accion = "Informar avance"

    def __init__(self, ident):
        super().__init__(ident)
        self.planificacion = MetasActividad(self)
        self.pila.addWidget(self.planificacion)
        self.informes = InformesActividad(self)
        self.pila.addWidget(self.informes)
        self.b_informes.clicked.connect(self.pedir_informes)

    def crear_panel(self):
        self.duracion = self.numero("Duración estimada", 9999, " días")
        self.duracion.setSpecialValueText("Sin estimar")
        self.avance = self.numero("Avance", 100, " %")
        self.atraso = self.numero("Atraso", 9999, " días")
        self.anterior = self.indicador("Etapa anterior", "")
        self.campos = (self.duracion, self.atraso, self.avance)
        for campo in self.campos:
            campo.setEnabled(False)
            campo.setKeyboardTracking(False)
            campo.valueChanged.connect(self.emitir_campos)

    edicion = pyqtSignal(int, int, int)

    def emitir_campos(self):
        self.edicion.emit(self.duracion.value(), self.atraso.value(), self.avance.value())

    def mostrar_campos(self, duracion, atraso, avance, manual):
        for campo, valor in zip(self.campos, (duracion, atraso, avance)):
            with QSignalBlocker(campo):
                campo.setValue(valor)
                campo.setEnabled(True)
        self.avance.setEnabled(manual)
        self.avance.setToolTip("" if manual else "El avance se calcula desde las metas")

    abrir_informes = pyqtSignal(str, str)

    def pedir_informes(self):
        self.abrir_informes.emit(self.informes.texto.toPlainText(), self.entrada.text())
