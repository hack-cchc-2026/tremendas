from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QWidget, QLabel, QComboBox, QVBoxLayout, QHBoxLayout,
                             QPlainTextEdit, QPushButton, QScrollArea)
from agentes.agente_a.frontend.ventanas.resumen import Cronograma
from comun.tema_nexoobra import ESTILO_BASE, cargar_fuentes, marca, leyenda_gantt


class Ventana0(QWidget):
    seleccionar = pyqtSignal(int)
    evaluar = pyqtSignal(int, str)

    def __init__(self):
        super().__init__()
        cargar_fuentes()
        self.setWindowTitle("NexoObra | 0 · Dirección general")
        pantalla=self.screen().availableGeometry()
        self.resize(min(1400,pantalla.width()-36),min(900,pantalla.height()-64))
        self.setStyleSheet(ESTILO_BASE)
        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(28,24,28,18)
        raiz.setSpacing(12)
        raiz.addWidget(marca())
        cabecera = QHBoxLayout()
        titulo = QLabel("Supervisión de obras")
        titulo.setObjectName("titulo")
        cabecera.addWidget(titulo)
        cabecera.addStretch()
        cabecera.addWidget(QLabel("Obra"))
        self.obras = QComboBox()
        self.obras.setMinimumWidth(255)
        self.obras.activated.connect(lambda _: self.seleccionar.emit(self.obras.currentData()))
        cabecera.addWidget(self.obras)
        raiz.addLayout(cabecera)
        self.resumen = QLabel("Cargando obras…")
        self.resumen.setObjectName("dato")
        raiz.addWidget(self.resumen)
        raiz.addWidget(QLabel("Carta Gantt"))
        raiz.addWidget(leyenda_gantt())
        scroll = QScrollArea()
        self.gantt = Cronograma()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.gantt)
        raiz.addWidget(scroll, 3)
        inferior = QHBoxLayout()
        formulario = QVBoxLayout()
        formulario.addWidget(QLabel("Calidad de la obra"))
        self.nota = QComboBox()
        self.nota.addItem("Selecciona una nota del 1 al 7", 0)
        for valor in range(1,8):
            self.nota.addItem(str(valor), valor)
        formulario.addWidget(self.nota)
        self.texto = QPlainTextEdit()
        self.texto.setPlaceholderText("Observaciones y mejoras sugeridas")
        formulario.addWidget(self.texto)
        self.guardar = QPushButton("Guardar evaluación")
        self.guardar.setEnabled(False)
        self.guardar.clicked.connect(lambda: self.evaluar.emit(self.nota.currentData(), self.texto.toPlainText()))
        formulario.addWidget(self.guardar)
        inferior.addLayout(formulario, 2)
        registro = QVBoxLayout()
        registro.addWidget(QLabel("Historial de calidad"))
        self.historial = QPlainTextEdit()
        self.historial.setReadOnly(True)
        registro.addWidget(self.historial)
        inferior.addLayout(registro, 3)
        raiz.addLayout(inferior, 2)
        self.estado = QLabel()
        raiz.addWidget(self.estado)

    def listar(self, opciones, actual):
        self.obras.clear()
        for i, nombre in opciones:
            self.obras.addItem(nombre, i)
        self.obras.setCurrentIndex(self.obras.findData(actual))

    def mostrar(self, resumen, filas, total, historial, habilitado):
        self.resumen.setText(resumen)
        self.gantt.mostrar(filas, total)
        self.historial.setPlainText(historial)
        self.guardar.setEnabled(habilitado)

    def limpiar(self):
        self.texto.clear()
        self.nota.setCurrentIndex(0)
