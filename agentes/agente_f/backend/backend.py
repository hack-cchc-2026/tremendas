from PyQt6.QtCore import QObject, pyqtSignal


class BackendF(QObject):
    solicitar = pyqtSignal(dict)
    resultado = pyqtSignal(str, bool)
    sugerir = pyqtSignal(bool)
    ocupado = pyqtSignal(bool)

    def seleccionar(self, rol):
        self.sugerir.emit(rol == "B")

    def crear(self, rol, correo, ident, etapa):
        ident = ident.strip()
        if not correo.strip() or not ident:
            self.resultado.emit("Completa el correo y el nombre de usuario.",False)
            return
        self.ocupado.emit(True)
        self.solicitar.emit(dict(tipo="CREAR_USUARIO",rol=rol,correo=correo.strip(),usuario=ident,etapa=etapa))

    def recibir(self, msg):
        self.ocupado.emit(False)
        self.resultado.emit(msg["cuerpo"],msg["ok"])

    def desconectado(self):
        self.ocupado.emit(True)
        self.resultado.emit("Sin conexión con el servidor.",False)
