from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QSpinBox, QVBoxLayout
from ..estilo import Pagina, boton, tarjeta, texto


class MetasActividad(Pagina):
    editar = pyqtSignal(int, int)
    guardar_metas = pyqtSignal(list)

    def __init__(self, ventana):
        super().__init__("Metas", "Edita el nombre o el porcentaje en cada tarjeta. Guarda para actualizar la carta Gantt.")
        acciones = QHBoxLayout()
        self.nueva = boton("+  Nueva meta")
        self.nueva.clicked.connect(lambda: self.fila("", 0))
        self.confirmar = boton("Guardar metas", "primario")
        self.confirmar.clicked.connect(self.guardar)
        acciones.addWidget(self.nueva)
        acciones.addStretch()
        acciones.addWidget(self.confirmar)
        self.caja.addLayout(acciones)
        self.estado = texto("", "suave")
        self.caja.addWidget(self.estado)
        tablero = QHBoxLayout()
        self.caja.addLayout(tablero)
        self.columnas = {}
        self.tarjetas = []
        for clave, nombre in (("pendiente","Pendientes"),("en curso","En proceso"),("completada","Completadas")):
            caja = QVBoxLayout()
            caja.addWidget(texto(nombre, "badge"))
            contenido = QVBoxLayout()
            self.columnas[clave] = contenido
            caja.addLayout(contenido)
            caja.addStretch()
            tablero.addLayout(caja, 1)
        self.caja.addStretch()

    def mostrar_metas(self, titulo, metas):
        self.titulo.setText(titulo)
        for card, *_ in self.tarjetas:
            card.hide()
            card.deleteLater()
        self.tarjetas.clear()
        for datos in metas:
            self.fila(*datos)

    def fila(self, nombre, avance, texto=""):
        card, l = tarjeta()
        campo = QLineEdit(nombre)
        campo.setMaxLength(80)
        campo.setPlaceholderText("Nombre de la meta")
        valor = QSpinBox()
        valor.setRange(0,100)
        valor.setSuffix(" %")
        valor.setKeyboardTracking(False)
        valor.setValue(avance)
        quitar = boton("Quitar")
        for w in (campo, valor, quitar):
            l.addWidget(w)
        item = (card, campo, valor)
        self.tarjetas.append(item)
        quitar.clicked.connect(lambda: self.quitar(item))
        valor.valueChanged.connect(lambda n: self.editar.emit(self.tarjetas.index(item), n))
        if texto:
            self.mostrar_estado(len(self.tarjetas)-1, texto)
        else:
            self.editar.emit(len(self.tarjetas)-1, avance)
        if not nombre:
            campo.setFocus()

    def mostrar_estado(self, fila, texto):
        card = self.tarjetas[fila][0]
        destino = self.columnas[texto]
        if destino.indexOf(card) < 0:
            destino.addWidget(card)

    def quitar(self, item):
        self.tarjetas.remove(item)
        item[0].hide()
        item[0].deleteLater()

    def guardar(self):
        self.guardar_metas.emit([dict(nombre=n.text(), avance=v.value()) for _,n,v in self.tarjetas])
