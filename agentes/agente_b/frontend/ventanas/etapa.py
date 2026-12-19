from PyQt6.QtCore import pyqtSignal, QSignalBlocker
from PyQt6.QtWidgets import QSpinBox, QFormLayout
from ..estilo import Pagina, boton, tarjeta, texto


class Etapa(Pagina):
    edicion = pyqtSignal(int, int, int)

    def __init__(self):
        super().__init__("Mi etapa", "Los cambios se envían al servidor al confirmar cada campo.")
        card, l = tarjeta()
        self.nombre = texto("Esperando planificación…", "h")
        l.addWidget(self.nombre)
        form = QFormLayout()
        form.setSpacing(18)
        l.addLayout(form)
        self.campos = []
        for nombre, limite, unidad in (("Duración estimada",9999," días"),("Atraso",9999," días"),("Avance",100," %")):
            campo = QSpinBox()
            campo.setRange(0, limite)
            campo.setSuffix(unidad)
            campo.setKeyboardTracking(False)
            campo.setEnabled(False)
            campo.valueChanged.connect(self.emitir)
            form.addRow(nombre, campo)
            self.campos.append(campo)
        self.campos[0].setSpecialValueText("Sin estimar")
        self.ayuda = texto("", "suave")
        l.addWidget(self.ayuda)
        self.estado = texto("", "badge")
        l.addWidget(self.estado)
        self.caja.addWidget(card)
        self.metas = boton("Gestionar metas", "primario")
        self.caja.addWidget(self.metas)
        self.caja.addStretch()

    def emitir(self):
        self.edicion.emit(*(campo.value() for campo in self.campos))

    def mostrar_campos(self, duracion, atraso, avance, manual):
        for campo, valor in zip(self.campos, (duracion, atraso, avance)):
            with QSignalBlocker(campo):
                campo.setValue(valor)
                campo.setEnabled(True)
        self.campos[2].setEnabled(manual)
        self.ayuda.setText("Avance manual disponible." if manual else "El avance se calcula con las metas. Modifica sus porcentajes en el tablero.")
