from PyQt6.QtWidgets import QPlainTextEdit
from ..estilo import Pagina, boton


class Mensajes(Pagina):
    def __init__(self):
        super().__init__("Mensajes", "Reportes enviados y comunicaciones recibidas en esta sesión.")
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setPlaceholderText("Todavía no hay mensajes.")
        self.log.setMinimumHeight(260)
        self.caja.addWidget(self.log)
        self.responder = boton("Enviar un reporte", "primario")
        self.caja.addWidget(self.responder)
