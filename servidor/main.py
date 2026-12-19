import os
import socket
import sqlite3
import sys
import threading
import time

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from servidor import plan, usuarios, obras, jornadas, prevencion
from servidor.almacen import informes
import comun.protocolo as proto
from comun.parametros import HOST, PUERTO
from comun.permisos import puede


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
        self.plan_lock = threading.RLock()
        plan.iniciar()
        jornadas.iniciar()
        obras.exportar()
        self.lock = threading.Lock()

    def registrar(self, ident, conex):
        with self.lock:
            if (ident in self.conex):
                return False
            self.conex[ident] = conex
            return True

    def gestionar_plan(self, ident, conex, msg):
        with self.plan_lock:
            with self.lock:
                ids = set(self.conex)
                supervisor = self.conex.get("0")
                direccion = self.conex.get("A")
            try:
                respuesta = plan.gestionar(ident, msg, ids)
                if ident == "A":
                    conex.obra = respuesta["obra"]
                if respuesta["accion"] != "leer":
                    obras.exportar()
                conex.enviar(respuesta)
                if supervisor and respuesta["accion"] != "leer":
                    self.supervisar("0", supervisor, {})
                if respuesta["accion"] == "reprogramar":
                    with self.lock:
                        encargado = self.conex.get(msg["etapa"])
                    if encargado:
                        plan_b = plan.gestionar(msg["etapa"], {}, ids)
                        plan_b["accion"] = "reprogramar"
                        encargado.enviar(plan_b)
                if direccion and respuesta["accion"] == "guardar":
                    direccion.enviar(plan.gestionar("A", {"obra": getattr(direccion, "obra", 1)}, ids))
            except ValueError as error:
                conex.enviar({"tipo": "PLAN", "error": str(error)})
            except (sqlite3.Error, KeyError, TypeError, OverflowError):
                conex.enviar({"tipo": "PLAN", "error": "No se pudo actualizar la planificación."})

    def gestionar_jornada(self, ident, conex, msg):
        # Serializa cambios y notificaciones; nunca llama al proveedor de IA en el bus.
        with self.plan_lock:
            try:
                respuesta,cambios=jornadas.registrar(ident,msg)
                conex.enviar(respuesta)
                for cambio in cambios:
                    with self.lock:
                        destino=self.conex.get(cambio["etapa"])
                    if destino:destino.enviar(cambio)
            except (ValueError,KeyError,TypeError) as error:
                conex.enviar(dict(tipo="JORNADA",error=str(error)[:180],fecha=msg.get("fecha")))
            except sqlite3.Error:
                conex.enviar(dict(tipo="JORNADA",error="No fue posible guardar la jornada.",fecha=msg.get("fecha")))

    def supervisar(self, ident, conex, msg):
        with self.plan_lock:
            try:
                resultado = obras.gestionar(ident, msg)
                if resultado["accion"] != "leer":
                    obras.exportar()
                conex.enviar(resultado)
            except ValueError as error:
                conex.enviar(dict(tipo="OBRAS", error=str(error)))
            except (sqlite3.Error, OverflowError):
                conex.enviar(dict(tipo="OBRAS", error="No se pudo actualizar la obra."))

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

        datos = msg.get("datos")
        if not isinstance(datos, dict):
            datos = {}
        if datos:
            datos["autor"] = origen
            try:
                plan.registrar_objeto(origen, destino, datos)
            except sqlite3.Error:
                orig.enviar({"tipo": "ERROR", "cuerpo": "No se pudo guardar el reporte."})
                return
        etapa = origen if origen.startswith("B") else str(datos.get("etapa", ""))
        obra = plan.obra_de_etapa(etapa) if etapa else 1
        dest.enviar({
            "obra": obra,
            "datos": datos,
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
            for intento in range(6):
                reg = proto.recibir(self.sock)
                usuario = str(reg.get("origen", "")).strip()
                if reg.get("tipo") != "REGISTRO":
                    proto.enviar(self.sock, {"tipo": "ERROR", "cuerpo": "Registro inválido"})
                    return
                try:
                    autorizado = usuarios.autenticar(usuario, reg.get("clave"), reg.get("nueva"))
                except ValueError as error:
                    proto.enviar(self.sock, {"tipo": "ACCESO_ERROR", "cuerpo": str(error)})
                    continue
                if autorizado:
                    ident = autorizado
                    break
                proto.enviar(self.sock, {"tipo": "CAMBIO"})
            else:
                return
            conex = Conexion(self.sock, ident)
            with self.bus.plan_lock:
                if ident.startswith("B") and not plan.existe(ident):
                    proto.enviar(self.sock, {"tipo": "ERROR", "cuerpo": "A debe activar esta etapa."})
                    return
                registrado = self.bus.registrar(ident, conex)
            if not registrado:
                proto.enviar(self.sock, {"tipo": "ERROR", "cuerpo": ident + " ya está conectado"})
                return
            registrado = True
            print("[LOG] Se conectó " + ident)
            conex.enviar({"tipo": "OK", "identificador": ident, "cuerpo": "Registrado como " + ident})
            self.bus.avisar()
            if ident == "0":
                self.bus.supervisar(ident, conex, {})
            if ident[0] in "AB":
                self.bus.gestionar_plan(ident, conex, {})
            while (True):
                msg = proto.recibir(self.sock)
                if msg.get("tipo") == "CREAR_USUARIO":
                    try:
                        respuesta = usuarios.crear(ident, msg)
                        conex.enviar(dict(tipo="USUARIO", ok=True, cuerpo=respuesta))
                    except ValueError as error:
                        conex.enviar(dict(tipo="USUARIO", ok=False, cuerpo=str(error)))
                    except sqlite3.Error:
                        conex.enviar(dict(tipo="USUARIO", ok=False, cuerpo="No se pudo guardar la cuenta."))
                elif msg.get("tipo") == "OBRAS":
                    self.bus.supervisar(ident, conex, msg)
                elif msg.get("tipo") == "JORNADA":
                    self.bus.gestionar_jornada(ident, conex, msg)
                elif msg.get("tipo") == "PREVENCION":
                    obra = msg.get("obra")
                    try:
                        conex.enviar(prevencion.consultar(ident, obra))
                    except (ValueError, sqlite3.Error):
                        conex.enviar(dict(tipo="PREVENCION", obra=obra, error="Consulta de prevención no disponible."))
                elif msg.get("tipo") == "PLAN":
                    self.bus.gestionar_plan(ident, conex, msg)
                elif msg.get("tipo") in ("GUARDAR_INFORME", "LISTAR_INFORMES"):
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
