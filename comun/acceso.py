from PyQt6.QtCore import QObject, pyqtSignal, Qt
from PyQt6.QtWidgets import (QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout,
                             QStackedWidget, QWidget)



class Acceso(QObject):
    solicitar = pyqtSignal(dict)
    error = pyqtSignal(str)
    cambiar = pyqtSignal()
    aceptado = pyqtSignal(str)
    ocupado = pyqtSignal(bool)

    def __init__(self, ident):
        super().__init__()
        self.ident = ident
        self.clave = ""

    def ingresar(self, usuario, clave):
        self.ident = usuario.strip()
        if not self.ident:
            self.error.emit("Escribe tu nombre de usuario.")
            return
        if not clave:
            self.error.emit("Escribe tu contraseña.")
            return
        self.clave = clave
        self.ocupado.emit(True)
        self.solicitar.emit(dict(tipo="REGISTRO", origen=self.ident, clave=clave))

    def guardar(self, nueva, repetir):
        if not 8 <= len(nueva.strip()) <= 256 or nueva == self.clave:
            self.error.emit("Elige una contraseña nueva de al menos 8 caracteres.")
        elif nueva != repetir:
            self.error.emit("Las contraseñas no coinciden.")
        else:
            self.ocupado.emit(True)
            self.solicitar.emit(dict(tipo="REGISTRO", origen=self.ident, clave=self.clave, nueva=nueva))

    def respuesta(self, msg):
        self.ocupado.emit(False)
        self.error.emit("")
        if msg["tipo"] == "CAMBIO":
            self.cambiar.emit()
        elif msg["tipo"] == "OK":
            self.clave = ""
            self.aceptado.emit(msg["identificador"])
        else:
            self.error.emit(msg["cuerpo"])


class Inicio(QDialog):
    ingresar = pyqtSignal(str, str)
    guardar = pyqtSignal(str, str)

    def __init__(self, ident):
        super().__init__()
        self.setWindowTitle("Tremendas · Acceso")
        self.setFixedWidth(434)
        self.setStyleSheet("""
            QWidget {background:#f4f8f6;color:#153936;font:15px 'Segoe UI'}
            #titulo {font:700 25px 'Segoe UI'}
            #marca {color:#006e60;font:bold 14px 'Segoe UI';letter-spacing:2px}
            QLineEdit {padding:12px;background:white;border:1px solid #aecac4;border-radius:10px}
            QPushButton {background:#006e60;color:white;border-radius:11px;padding:14px;font-weight:bold}
            QPushButton:disabled {background:#749c96}
            #error {color:#a33920}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(26,24,26,22)
        layout.setSpacing(14)
        marca = QLabel("TREMENDAS")
        marca.setObjectName("marca")
        layout.addWidget(marca)
        self.titulo = QLabel("Iniciar sesión")
        self.titulo.setObjectName("titulo")
        layout.addWidget(self.titulo)
        self.usuario = QLineEdit(ident)
        self.usuario.setPlaceholderText("Nombre de usuario")
        self.pila = QStackedWidget()
        layout.addWidget(self.pila)
        def campo(nombre):
            widget = QLineEdit()
            widget.setPlaceholderText(nombre)
            widget.setEchoMode(QLineEdit.EchoMode.Password)
            widget.setMaxLength(256)
            return widget
        self.clave = campo("Contraseña")
        self.nueva = campo("Nueva contraseña")
        self.repetir = campo("Repite la nueva contraseña")
        self.entrar = QPushButton("Iniciar sesión")
        self.confirmar = QPushButton("Guardar y entrar")
        for controles in [(self.usuario,self.clave,self.entrar),
                          (QLabel("Usa al menos 8 caracteres."),self.nueva,self.repetir,self.confirmar)]:
            pagina = QWidget()
            caja = QVBoxLayout(pagina)
            caja.setContentsMargins(0,0,0,0)
            caja.setSpacing(12)
            for control in controles:
                caja.addWidget(control)
            caja.addStretch()
            self.pila.addWidget(pagina)
        self.estado = QLabel()
        self.estado.setWordWrap(True)
        self.estado.setObjectName("error")
        self.estado.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.estado)
        self.entrar.clicked.connect(lambda: self.ingresar.emit(self.usuario.text(), self.clave.text()))
        self.confirmar.clicked.connect(lambda: self.guardar.emit(self.nueva.text(),self.repetir.text()))
        self.bloquear(True)

    def bloquear(self, ocupado):
        self.entrar.setDisabled(ocupado)
        self.confirmar.setDisabled(ocupado)

    def mostrar_cambio(self):
        self.titulo.setText("Crea tu contraseña")
        self.clave.clear()
        self.pila.setCurrentIndex(1)
        self.nueva.setFocus()
        self.confirmar.setDefault(True)
