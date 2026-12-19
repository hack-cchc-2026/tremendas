from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtWidgets import QPlainTextEdit
from ..estilo import Vista, etiqueta, boton, icono


class Voz(Vista):
    usar = pyqtSignal(str)
    alternar = pyqtSignal()
    edicion = pyqtSignal(str)

    def __init__(self):
        super().__init__("Reporte por voz")
        self.nota = etiqueta("Simulación · Micrófono apagado", "nota")
        self.contador = etiqueta("00:00", "dato")
        self.contador.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.accion = boton("Simular grabación", lambda: self.alternar.emit(), "principal")
        self.accion.setIcon(icono("voz", "white"))
        self.accion.setIconSize(QSize(26, 26))
        self.accion.setMinimumHeight(74)
        self.resultado = QPlainTextEdit()
        self.resultado.setPlaceholderText("Al detener la simulación aparecerá un ejemplo de transcripción.")
        self.siguiente = boton("Usar texto y elegir categoría", self.continuar, "voz")
        self.agregar(self.nota, self.contador, self.accion, self.resultado, self.siguiente)
        self.resultado.textChanged.connect(self.emitir_texto)
        self.siguiente.setEnabled(False)
        self.reiniciar()

    def emitir_texto(self):
        self.edicion.emit(self.resultado.toPlainText())

    def reiniciar(self):
        self.contador.setText("00:00")
        self.accion.setText("Simular grabación")
        self.resultado.clear()
        self.resultado.setReadOnly(True)

    def grabando(self):
        self.accion.setText("Detener simulación")

    def mostrar_ejemplo(self, texto):
        self.accion.setText("Repetir simulación")
        self.resultado.setReadOnly(False)
        self.resultado.setPlainText(texto)

    def continuar(self):
        self.usar.emit(self.resultado.toPlainText())
