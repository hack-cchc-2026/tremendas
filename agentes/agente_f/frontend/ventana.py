from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QLineEdit, QPushButton, QSpinBox, QHBoxLayout, QGroupBox, QFormLayout, QFrame
from comun.parametros import ROLES
from comun.tema_nexoobra import ESTILO_BASE, cargar_fuentes
from comun.menu_lateral import MenuLateral
from comun.perfil_usuario import PerfilUsuario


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
        exterior = QHBoxLayout(self)
        exterior.setContentsMargins(0,0,0,0)
        exterior.setSpacing(0)
        self.menu = MenuLateral("Administración")
        exterior.addWidget(self.menu)
        crear = self.menu.agregar("crear","Crear usuario","personas")
        crear.clicked.connect(lambda: self.correo.setFocus())
        self.menu.activar("crear")
        layout = QVBoxLayout()
        exterior.addLayout(layout,1)
        layout.setContentsMargins(28,28,28,28)
        layout.setSpacing(12)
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
        marco = QFrame()
        marco.setObjectName("header")
        cabecera = QHBoxLayout(marco)
        cabecera.setContentsMargins(12,10,12,10)
        cabecera.addWidget(titulo)
        cabecera.addStretch()
        self.perfil_usuario = PerfilUsuario("Administración de usuarios", "F")
        cabecera.addWidget(self.perfil_usuario)
        layout.addWidget(marco)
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

    def mostrar_perfil(self, nombre):
        self.perfil_usuario.mostrar(nombre)

    def sugerir(self, mostrar_etapa):
        self.etapa.setVisible(mostrar_etapa)
        self.estado.clear()

    def mostrar(self, texto, ok):
        self.estado.setStyleSheet("color:#33E2CA" if ok else "color:#FF8782")
        self.estado.setText(texto)
        if ok:
            self.correo.clear()
            self.ident.clear()
