from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QLineEdit, QPushButton, QSpinBox
from comun.parametros import ROLES
from comun.tema_nexoobra import ESTILO_BASE, cargar_fuentes, marca


class VentanaF(QWidget):
    crear = pyqtSignal(str,str,str,int)
    seleccionar = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        cargar_fuentes()
        self.setWindowTitle("NexoObra | F · Administración")
        self.resize(460,550)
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
        for w in (logotipo,titulo,QLabel("Tipo de agente"),self.rol,QLabel("Correo electrónico"),
                  self.correo,QLabel("Nombre de usuario"),self.ident,self.etapa,nota,self.boton,self.estado):
            layout.addWidget(w)
        layout.addStretch()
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
