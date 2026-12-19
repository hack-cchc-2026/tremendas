from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QWidget, QLabel, QComboBox, QVBoxLayout, QHBoxLayout,
                             QPlainTextEdit, QPushButton, QScrollArea, QStackedWidget, QFrame)
from agentes.agente_a.frontend.ventanas.resumen import Cronograma
from comun.tema_nexoobra import ESTILO_BASE, cargar_fuentes, leyenda_gantt
from comun.menu_lateral import MenuLateral
from comun.perfil_usuario import PerfilUsuario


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
        exterior = QHBoxLayout(self)
        exterior.setContentsMargins(0,0,0,0)
        exterior.setSpacing(0)
        self.menu = MenuLateral("Supervisión de obras")
        exterior.addWidget(self.menu)
        self.menu.agregar("panel","Resumen","inicio").clicked.connect(lambda: self.mostrar_vista("panel"))
        self.menu.agregar("calidad","Evaluación de calidad","prevencion").clicked.connect(lambda: self.mostrar_vista("calidad"))
        raiz = QVBoxLayout()
        exterior.addLayout(raiz,1)
        raiz.setContentsMargins(28,24,28,18)
        raiz.setSpacing(12)
        marco = QFrame()
        marco.setObjectName("header")
        cabecera = QHBoxLayout(marco)
        cabecera.setContentsMargins(12,10,12,10)
        titulo = QLabel("Supervisión de obras")
        titulo.setObjectName("titulo")
        cabecera.addWidget(titulo)
        cabecera.addStretch()
        self.perfil_usuario = PerfilUsuario("Director general", "0")
        cabecera.addWidget(self.perfil_usuario)
        raiz.addWidget(marco)
        fila_obra = QHBoxLayout()
        fila_obra.addWidget(QLabel("Obra"))
        self.obras = QComboBox()
        self.obras.setMinimumWidth(255)
        self.obras.activated.connect(lambda _: self.seleccionar.emit(self.obras.currentData()))
        fila_obra.addWidget(self.obras,1)
        raiz.addLayout(fila_obra)
        self.resumen = QLabel("Cargando obras…")
        self.resumen.setObjectName("dato")
        raiz.addWidget(self.resumen)
        self.pila = QStackedWidget()
        raiz.addWidget(self.pila,1)
        panel = QWidget()
        resumen_layout = QVBoxLayout(panel)
        resumen_layout.addWidget(QLabel("Carta Gantt"))
        resumen_layout.addWidget(leyenda_gantt())
        self.pila.addWidget(panel)
        scroll = QScrollArea()
        self.gantt = Cronograma()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.gantt)
        resumen_layout.addWidget(scroll,1)
        calidad = QWidget()
        calidad_layout = QVBoxLayout(calidad)
        self.pila.addWidget(calidad)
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
        calidad_layout.addLayout(inferior, 1)
        self.estado = QLabel()
        raiz.addWidget(self.estado)
        self.mostrar_vista("panel")

    def mostrar_perfil(self, nombre):
        self.perfil_usuario.mostrar(nombre)

    def mostrar_vista(self, clave):
        self.pila.setCurrentIndex(0 if clave=="panel" else 1)
        self.menu.activar(clave)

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
