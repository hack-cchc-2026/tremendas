from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QLineEdit, QPushButton, QSpinBox
from comun.parametros import ROLES


class VentanaF(QWidget):
    crear = pyqtSignal(str,str,str,int)
    seleccionar = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tremendas | F · Administración")
        self.resize(460,550)
        self.setStyleSheet("""
            QWidget {background:#f4f8f6;color:#153936;font:15px 'Segoe UI'}
            #titulo {font:700 26px 'Segoe UI'}
            #marca {color:#006e60;font:bold 14px 'Segoe UI';letter-spacing:2px}
            QLineEdit,QComboBox,QSpinBox {padding:11px;background:white;border:1px solid #aecac4;border-radius:9px}
            QPushButton {background:#006e60;color:white;border-radius:11px;padding:14px;font-weight:bold}
            QPushButton:disabled {background:#749c96}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28,28,28,28)
        layout.setSpacing(12)
        marca = QLabel("TREMENDAS    /    F")
        marca.setObjectName("marca")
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
        for w in (marca,titulo,QLabel("Tipo de agente"),self.rol,QLabel("Correo electrónico"),
                  self.correo,QLabel("Nombre de usuario"),self.ident,self.etapa,nota,self.boton,self.estado):
            layout.addWidget(w)
        layout.addStretch()
        self.rol.currentIndexChanged.connect(lambda: self.seleccionar.emit(self.rol.currentData()))
        self.boton.clicked.connect(lambda: self.crear.emit(self.rol.currentData(),self.correo.text(),self.ident.text(),self.etapa.value()))

    def sugerir(self, mostrar_etapa):
        self.etapa.setVisible(mostrar_etapa)
        self.estado.clear()

    def mostrar(self, texto, ok):
        self.estado.setStyleSheet("color:#006e60" if ok else "color:#ab3922")
        self.estado.setText(texto)
        if ok:
            self.correo.clear()
            self.ident.clear()
