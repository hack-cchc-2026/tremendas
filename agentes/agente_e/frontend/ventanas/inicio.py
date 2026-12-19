from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QLineEdit
from ..estilo import Vista, etiqueta, boton, portada


class InicioSesion(Vista):
    ingresar = pyqtSignal(str)

    def __init__(self, ident):
        super().__init__("Iniciar sesión")
        self.columna.insertWidget(0, portada())
        self.usuario = QLineEdit(ident)
        self.usuario.setReadOnly(True)
        self.clave = QLineEdit()
        self.clave.setEchoMode(QLineEdit.EchoMode.Password)
        self.clave.setPlaceholderText("Ingresa tu PIN")
        self.clave.setMaxLength(4)
        self.entrar = boton("Iniciar sesión", self.validar, "principal")
        self.clave.returnPressed.connect(self.validar)
        self.error = etiqueta("", "nota")
        self.agregar(etiqueta("Usa el PIN de prueba 1234 para explorar tu jornada.", "nota"),
                     etiqueta("Identificador"), self.usuario, etiqueta("PIN"),
                     self.clave, self.entrar, self.error)
        self.columna.addStretch()

    def validar(self):
        pin = self.clave.text()
        self.clave.clear()
        self.ingresar.emit(pin)
