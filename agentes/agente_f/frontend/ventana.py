from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QLineEdit, QPushButton, QSpinBox, QHBoxLayout, QGroupBox, QFormLayout
from comun.parametros import ROLES
from comun.tema_nexoobra import ESTILO_BASE, cargar_fuentes, marca


class VentanaF(QWidget):
    crear = pyqtSignal(str,str,str,int)
    seleccionar = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        cargar_fuentes()
        self.setWindowTitle("NexoObra | F · Administración")
        pantalla=self.screen().availableGeometry()
        self.resize(min(1300,pantalla.width()-36),min(850,pantalla.height()-64))
        self.setStyleSheet(ESTILO_BASE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28,28,28,28)
        layout.setSpacing(12)
        logotipo = marca()
        titulo = QLabel("Crear usuario")
        titulo.setObjectName("titulo")
        self.rol = QComboBox()
        for rol in "ABCDE0":
            self.rol.addItem(rol+" · "+ROLES[rol],rol)
        self.correo = QLineEdit()
        self.correo.setPlaceholderText("nombre@empresa.cl")
        self.ident = QLineEdit()
        self.ident.setPlaceholderText("Ej. lu")
        self.etapa = QSpinBox()
        self.etapa.setRange(1,999999999)
        self.etapa.setPrefix("Etapa B")
        self.boton = QPushButton("Crear usuario")
        self.estado = QLabel()
        self.estado.setTextFormat(Qt.TextFormat.PlainText)
        self.estado.setWordWrap(True)
        nota = QLabel("La contraseña inicial es 1234. Se cambia al primer ingreso.")
        nota.setWordWrap(True)
        layout.addWidget(logotipo)
        layout.addWidget(titulo)
        columnas=QHBoxLayout()
        columnas.setSpacing(24)
        layout.addLayout(columnas,1)
        datos=QGroupBox("Datos de acceso")
        form=QFormLayout(datos)
        form.setSpacing(16)
        form.addRow("Tipo de agente", self.rol)
        form.addRow("Correo electrónico", self.correo)
        form.addRow("Nombre de usuario", self.ident)
        form.addRow(self.etapa)
        columnas.addWidget(datos,3)
        confirmar=QGroupBox("Configuración de la cuenta")
        opciones=QVBoxLayout(confirmar)
        opciones.addWidget(nota)
        opciones.addWidget(self.boton)
        opciones.addWidget(self.estado)
        opciones.addStretch()
        columnas.addWidget(confirmar,2)
        layout.addStretch(1)
        self.rol.currentIndexChanged.connect(lambda: self.seleccionar.emit(self.rol.currentData()))
        self.boton.clicked.connect(lambda: self.crear.emit(self.rol.currentData(),self.correo.text(),self.ident.text(),self.etapa.value()))

    def sugerir(self, mostrar_etapa):
        self.etapa.setVisible(mostrar_etapa)
        self.estado.clear()

    def mostrar(self, texto, ok):
        self.estado.setStyleSheet("color:#33E2CA" if ok else "color:#FF8782")
        self.estado.setText(texto)
        if ok:
            self.correo.clear()
            self.ident.clear()
