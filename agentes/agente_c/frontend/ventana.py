from .ventanas.informes import InformesCostos
from PyQt6.QtCore import pyqtSignal, QSignalBlocker
from comun.ventana import Ventana


class VentanaC(Ventana):
    titulo = "Control de costos"
    seccion = "Presupuesto por etapa · CLP"

    def __init__(self, ident):
        super().__init__(ident)
        self.informes = InformesCostos(self)
        self.pila.addWidget(self.informes)
        self.b_informes.clicked.connect(self.pedir_informes)

    def crear_panel(self):
        self.fase = self.etapa()
        self.presupuesto = self.numero("Presupuesto")
        self.gasto = self.numero("Gasto acumulado")
        self.saldo = self.indicador("Balance", "Disponible $0")
        self.presupuesto.valueChanged.connect(self.emitir_montos)
        self.gasto.valueChanged.connect(self.emitir_montos)

    edicion = pyqtSignal(int, int)

    def emitir_montos(self):
        self.edicion.emit(self.presupuesto.value(), self.gasto.value())

    def mostrar_montos(self, presupuesto, gasto):
        with QSignalBlocker(self.presupuesto), QSignalBlocker(self.gasto):
            self.presupuesto.setValue(presupuesto)
            self.gasto.setValue(gasto)

    def cambiar_color(self, exceso):
        color = "#b23920" if exceso else "#08776f"
        self.saldo.setStyleSheet(f"color:{color};font-weight:bold")

    abrir_informes = pyqtSignal(str, str)

    def pedir_informes(self):
        self.abrir_informes.emit(self.informes.texto.toPlainText(), self.entrada.text())
