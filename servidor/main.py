import os
import socket
import sqlite3
import sys
import threading
import time

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from servidor.almacen import informes
import comun.protocolo as proto
from comun.parametros import HOST, PUERTO
from comun.permisos import puede, valido


class Conexion:
    def __init__(self, sock, ident):
        self.sock = sock
        self.id = ident
        self.lock = threading.Lock()

    def enviar(self, dic):
        with self.lock:
            try:
                proto.enviar(self.sock, dic)
            except OSError:
                pass


class Bus:
    def __init__(self):
        self.conex = {}
        self.lock = threading.Lock()

    def registrar(self, ident, conex):
        with self.lock:
            if (ident in self.conex):
                return False
            self.conex[ident] = conex
            return True

    def quitar(self, ident):
        with self.lock:
            self.conex.pop(ident, None)

    def avisar(self):
        with self.lock:
            ids = sorted(self.conex.keys())
            todas = list(self.conex.values())
        for c in todas:
            c.enviar({"tipo": "CONECTADOS", "cuerpo": ids.copy()})

    def rutear(self, origen, msg):
        destino = str(msg.get("destino", ""))
        cuerpo = str(msg.get("cuerpo", ""))
        with self.lock:
            orig = self.conex.get(origen)
            dest = self.conex.get(destino)

        if (not puede(origen, destino)):
            print("[BUS] Rechazado " + origen + " -> " + destino + " (sin permiso)")
            orig.enviar({"tipo": "ERROR", "cuerpo": "No puedes enviar a " + destino})
            return
        if (dest is None):
            print("[BUS] Rechazado " + origen + " -> " + destino + " (desconectado)")
            orig.enviar({"tipo": "ERROR", "cuerpo": destino + " no está conectado"})
            return

        dest.enviar({
            "tipo": "SENAL",
            "origen": origen,
            "destino": destino,
            "cuerpo": cuerpo,
            "hora": time.strftime("%H:%M:%S")
        })
        print("[BUS] " + origen + " -> " + destino + ": " + cuerpo)


class Manejador(threading.Thread):
    def __init__(self, sock, bus):
        super().__init__(daemon=True)
        self.sock = sock
        self.bus = bus

    def run(self):
        ident = "?"
        conex = None
        registrado = False
        try:
            reg = proto.recibir(self.sock)
            ident = str(reg.get("origen", ""))
            if (reg.get("tipo") != "REGISTRO" or not valido(ident)):
                proto.enviar(self.sock, {"tipo": "ERROR", "cuerpo": "Registro inválido"})
                return
            conex = Conexion(self.sock, ident)
            if (not self.bus.registrar(ident, conex)):
                proto.enviar(self.sock, {"tipo": "ERROR", "cuerpo": ident + " ya está conectado"})
                return
            registrado = True
            print("[LOG] Se conectó " + ident)
            conex.enviar({"tipo": "OK", "cuerpo": "Registrado como " + ident})
            self.bus.avisar()
            while (True):
                msg = proto.recibir(self.sock)
                if msg.get("tipo") in ("GUARDAR_INFORME", "LISTAR_INFORMES"):
                    try:
                        respuesta = informes(ident, msg)
                    except ValueError as error:
                        respuesta = {"tipo": "INFORMES", "error": str(error)}
                    except sqlite3.Error:
                        respuesta = {"tipo": "INFORMES", "error": "Error al acceder a SQLite."}
                    conex.enviar(respuesta)
                else:
                    self.bus.rutear(ident, msg)
        except (EOFError, OSError, ValueError):
            print("[LOG] Agente " + ident + " se desconectó")
        finally:
            if (registrado):
                self.bus.quitar(ident)
                self.bus.avisar()
            try:
                self.sock.close()
            except OSError:
                pass


def main():
    bus = Bus()
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, PUERTO))
    srv.listen()
    print("[LOG] Bus escuchando en " + HOST + ":" + str(PUERTO))
    while (True):
        sock, _ = srv.accept()
        Manejador(sock, bus).start()


if __name__ == "__main__":
    main()
