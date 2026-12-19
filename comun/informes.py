from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                             QPlainTextEdit, QPushButton, QListWidget, QTabWidget, QWidget)


class Informes(QWidget):
    crear = pyqtSignal(str, str)
    cambiar = pyqtSignal(int, str, str)
    actualizar = pyqtSignal(str, str)

    def __init__(self, ventana):
        super().__init__(ventana)
        self.ventana = ventana
        self.setWindowTitle("Informes · " + ventana.id)
        self.resize(560, 510)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        nuevo, historial = QWidget(), QWidget()
        self.tabs.addTab(nuevo, "Crear informe · " + self.area)
        self.tabs.addTab(historial, "Mis informes")
        form = QVBoxLayout(nuevo)
        self.titulo = QLineEdit()
        self.titulo.setMaxLength(100)
        self.texto = QPlainTextEdit()
        actualizar = QPushButton('Usar datos actuales del panel')
        actualizar.clicked.connect(self.refrescar)
        form.addWidget(actualizar)
        self.guardar = QPushButton("Guardar informe")
        for campo in (QLabel("Título"), self.titulo, QLabel("Revisa los datos y añade observaciones"),
                      self.texto, self.guardar):
            form.addWidget(campo)
        columna = QVBoxLayout(historial)
        self.lista = QListWidget()
        self.detalle = QPlainTextEdit()
        self.detalle.setReadOnly(True)
        columna.addWidget(self.lista)
        columna.addWidget(self.detalle)
        fila = QHBoxLayout()
        columna.addLayout(fila)
        self.anterior = QPushButton("Más recientes")
        self.siguiente = QPushButton("Más antiguos")
        fila.addWidget(self.anterior)
        fila.addWidget(self.siguiente)
        self.estado = QLabel()
        self.estado.setWordWrap(True)
        layout.addWidget(self.estado)

        self.guardar.clicked.connect(self.emitir)
        self.tabs.currentChanged.connect(self.cambio_pestana)

    def emitir(self):
        self.crear.emit(self.titulo.text(), self.texto.toPlainText())

    def refrescar(self):
        self.actualizar.emit("", self.ventana.entrada.text())

    def cambio_pestana(self, indice):
        self.cambiar.emit(indice, self.texto.toPlainText(), self.ventana.entrada.text())

    def mostrar_pestana(self, indice):
        self.tabs.blockSignals(True)
        self.tabs.setCurrentIndex(indice)
        self.tabs.blockSignals(False)

    def mostrar_borrador(self, titulo, contenido):
        self.titulo.setText(titulo)
        self.texto.setPlainText(contenido)

    def mostrar_historial(self, filas, anterior, siguiente):
        self.lista.clear()
        self.detalle.clear()
        self.lista.addItems(filas)
        self.anterior.setEnabled(anterior)
        self.siguiente.setEnabled(siguiente)
        self.lista.setCurrentRow(0)
