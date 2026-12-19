from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QSpinBox, QPlainTextEdit
from ..estilo import Vista, etiqueta, boton


class FormularioReporte(Vista):
    revisar = pyqtSignal(dict)

    def __init__(self):
        super().__init__("Reporte")
        self.etapa = QSpinBox()
        self.etapa.setRange(1, 9999)
        self.etapa.setPrefix("B")
        self.descripcion = QPlainTextEdit()
        self.descripcion.setPlaceholderText("¿Qué ocurrió y en qué lugar?")
        self.error = etiqueta("", "nota")
        self.agregar(etiqueta("Etapa"), self.etapa, etiqueta("Descripción"),
                     self.descripcion, self.error, boton("Revisar reporte", self.preparar, "principal"))

    def preparar(self):
        self.revisar.emit(dict(tipo=self.titulo.text(), etapa=self.etapa.text(),
                               descripcion=self.descripcion.toPlainText()))
