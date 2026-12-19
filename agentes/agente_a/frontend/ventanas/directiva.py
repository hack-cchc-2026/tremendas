from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QComboBox, QLineEdit, QPushButton, QVBoxLayout, QWidget
from ..estilo import etiqueta, tarjeta


class VistaDirectiva(QWidget):
    enviar = pyqtSignal(str,str)

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        layout.addWidget(etiqueta("Enviar directiva","titulo"))
        card, form = tarjeta()
        form.addWidget(etiqueta("Destinatario","campo"))
        self.combo = QComboBox()
        self.combo.setPlaceholderText("Selecciona destinatario")
        self.combo.setMinimumHeight(42)
        form.addWidget(self.combo)
        form.addWidget(etiqueta("Instrucción","campo"))
        self.entrada = QLineEdit()
        self.entrada.setPlaceholderText("Escribe una instrucción para el equipo")
        self.entrada.setMinimumHeight(50)
        form.addWidget(self.entrada)
        self.boton = QPushButton("Enviar directiva")
        self.boton.setEnabled(False)
        self.boton.setMinimumHeight(44)
        form.addWidget(self.boton)
        layout.addWidget(card)
        layout.addStretch()
        self.boton.clicked.connect(self.emitir)
        self.entrada.returnPressed.connect(self.boton.click)

    def emitir(self):
        self.enviar.emit(self.combo.currentText(),self.entrada.text())

    def mostrar_destinos(self,destinos):
        anterior = self.combo.currentText()
        self.combo.clear()
        self.combo.addItems(destinos)
        if anterior in destinos:
            self.combo.setCurrentText(anterior)
        self.boton.setEnabled(bool(destinos))
