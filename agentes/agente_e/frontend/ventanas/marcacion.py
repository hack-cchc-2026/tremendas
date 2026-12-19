from PyQt6.QtCore import pyqtSignal
from ..estilo import Vista, etiqueta, boton


class Marcacion(Vista):
    confirmar = pyqtSignal(str)

    def __init__(self, tipo):
        super().__init__("Registrar " + tipo)
        self.hora = etiqueta("", "dato")
        self.agregar(self.hora, etiqueta("Se usará la hora local al confirmar.", "nota"),
                     boton("Confirmar " + tipo, lambda: self.confirmar.emit(tipo), "principal"))
        self.columna.addStretch()
