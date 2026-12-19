from PyQt6.QtCore import QObject, pyqtSignal
from comun.inicio import Inicio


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


