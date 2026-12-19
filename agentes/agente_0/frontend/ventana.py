from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QWidget, QLabel, QComboBox, QVBoxLayout, QHBoxLayout,
                             QPlainTextEdit, QPushButton, QScrollArea)
from agentes.agente_a.frontend.ventanas.resumen import Cronograma


class Ventana0(QWidget):
    seleccionar = pyqtSignal(int)
    evaluar = pyqtSignal(int, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tremendas | 0 · Dirección general")
        self.resize(985, 710)
        self.setStyleSheet("""
            QWidget { background:#f2f6f7; color:#14374a; font:15px 'Segoe UI' }
            QLabel#titulo { font:bold 26px 'Segoe UI' }
            QLabel#dato { color:#006b61; font:bold 16px 'Segoe UI' }
            QComboBox,QPlainTextEdit,QScrollArea { background:white; padding:9px;
                border:1px solid #cadcde; border-radius:8px }
            QPushButton { background:#007469;color:white;font-weight:bold;padding:12px;border-radius:8px }
            QPushButton:disabled { background:#81989b }
        """)
        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(28,24,28,18)
        raiz.setSpacing(12)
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
        raiz.addWidget(QLabel("Carta Gantt    ·    Verde oscuro = completado    ·    Verde claro = pendiente    ·    Naranja = atraso"))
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
