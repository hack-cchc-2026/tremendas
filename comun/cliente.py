import socket
import threading

from PyQt6.QtCore import QThread, pyqtSignal

import comun.protocolo as proto
from comun.parametros import HOST, PUERTO


class Cliente(QThread):
    senal_mensaje = pyqtSignal(dict)
    senal_conectados = pyqtSignal(list)
    senal_plan = pyqtSignal(dict)
    senal_rcd = pyqtSignal(dict)
    senal_informes = pyqtSignal(dict)
    senal_estado = pyqtSignal(str)

    def __init__(self, ident):
        super().__init__()
        self.id = ident
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.lock = threading.Lock()

    def run(self):
        try:
            self.sock.connect((HOST, PUERTO))
            proto.enviar(self.sock, {"tipo": "REGISTRO", "origen": self.id})
        except OSError as e:
            self.senal_estado.emit("No se pudo conectar al servidor: " + str(e))
            return

        while (True):
            try:
                msg = proto.recibir(self.sock)
            except (EOFError, OSError, ValueError):
                self.senal_estado.emit("Conexión con el servidor perdida")
                break
            tipo = msg.get("tipo")
            if (tipo == "CONECTADOS"):
                self.senal_conectados.emit(msg.get("cuerpo", []).copy())
            elif tipo == "PLAN":
                self.senal_plan.emit(msg)
            elif tipo == "RCD":
                self.senal_rcd.emit(msg)
            elif tipo == "INFORMES":
                self.senal_informes.emit(msg)
            elif (tipo == "SENAL"):
                self.senal_mensaje.emit(msg)
            else:
                self.senal_estado.emit(str(msg.get("cuerpo", "")))

    def enviar_senal(self, destino, cuerpo, datos=None):
        msg = {"tipo": "SENAL", "origen": self.id, "destino": destino, "cuerpo": cuerpo}
        msg['datos'] = datos or {}
        self.enviar(msg)

    def enviar(self, msg):
        with self.lock:
            try:
                proto.enviar(self.sock, msg)
            except OSError:
                self.senal_estado.emit("No se pudo enviar la señal")

    def desconectar(self):
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.sock.close()

