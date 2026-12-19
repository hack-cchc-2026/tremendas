from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QComboBox, QLineEdit
from ..estilo import Pagina, boton, tarjeta, texto


class Reportes(Pagina):
    enviar = pyqtSignal(str, str)

    def __init__(self):
        super().__init__("Nuevo reporte", "Se incluirán el avance, las metas, el plazo y el atraso registrados.")
        card, l = tarjeta()
        self.destino = QComboBox()
        self.entrada = QLineEdit()
        self.entrada.setPlaceholderText("Observaciones del turno")
        self.enviar_boton = boton("Enviar reporte", "primario")
        self.enviar_boton.setEnabled(False)
        self.enviar_boton.clicked.connect(lambda: self.enviar.emit(self.destino.currentText(), self.entrada.text()))
        for w in (texto("Destinatario conectado","h"),self.destino,texto("Detalle"),self.entrada,self.enviar_boton):
            l.addWidget(w)
        self.caja.addWidget(card)
        self.caja.addStretch()

    def actualizar(self, destinos):
        anterior = self.destino.currentText()
        self.destino.clear()
        self.destino.addItems(destinos)
        self.destino.setPlaceholderText("Sin destinatarios disponibles")
        if anterior in destinos:
            self.destino.setCurrentText(anterior)
        self.enviar_boton.setEnabled(bool(destinos))
