from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QPlainTextEdit
from ..estilo import Vista, etiqueta, boton


class RevisionReporte(Vista):
    confirmar = pyqtSignal()

    def __init__(self):
        super().__init__("Revisar reporte")
        self.datos = etiqueta("", "dato")
        self.descripcion = QPlainTextEdit()
        self.descripcion.setReadOnly(True)
        self.agregar(self.datos, self.descripcion,
                     boton("Confirmar en la demo", lambda: self.confirmar.emit(), "principal"))
    def mostrar_datos(self, datos, descripcion):
        self.datos.setText(datos)
        self.descripcion.setPlainText(descripcion)
