"""Gestión RCD centralizada. Las comprobaciones son alertas documentales, no certificación legal."""
import math
import sqlite3
from contextlib import closing
from datetime import date
from servidor.almacen import RUTA

from comun.rcd import FACTORES, CLASES, DESTINOS, APLICA, PERMISO


def texto(msg, clave, obligatorio=False):
    valor = msg.get(clave, "")
    if not isinstance(valor, str) or len(valor) > 500 or (obligatorio and not valor.strip()):
        raise ValueError("Revisa el campo " + clave)
    return valor.strip()


def numero(msg, clave, requerido=False):
    valor = msg.get(clave)
    if valor is None and not requerido:
        return None
    if type(valor) not in (int, float) or not math.isfinite(valor) or not 0 <= valor <= 1e12:
        raise ValueError("Cantidad inválida: " + clave)
    return float(valor)


def opcion(msg, clave, opciones):
    valor = texto(msg, clave, True)
    if valor not in opciones:
        raise ValueError("Opción inválida: " + clave)
    return valor


def gestionar(autor, msg):
    rol = autor[0]
    accion = msg.get("accion", "listar")
    if rol not in "ABCDE":
        raise ValueError("Rol no autorizado")
    with closing(sqlite3.connect(RUTA)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS rcd_config (
            id INTEGER PRIMARY KEY CHECK(id=1), comuna TEXT, tipo TEXT, superficie REAL,
            aplica TEXT, plan TEXT, municipal TEXT, permiso TEXT)""")
        db.execute("""CREATE TABLE IF NOT EXISTS rcd_lotes (
            id INTEGER PRIMARY KEY, autor TEXT, fecha TEXT DEFAULT (date('now','localtime')),
            etapa TEXT, material TEXT, clase TEXT, volumen REAL, masa_kg REAL,
            destino TEXT DEFAULT 'Acopio', gestor TEXT DEFAULT '', autorizacion TEXT DEFAULT '',
            comprobante TEXT DEFAULT '', revision TEXT DEFAULT 'Pendiente',
            costo_clp REAL, justificacion TEXT DEFAULT '')""")
        if accion == "configurar" and rol == "A":
            db.execute("""INSERT OR REPLACE INTO rcd_config VALUES(1,?,?,?,?,?,?,?)""",
                       (texto(msg,"comuna",True), opcion(msg,"tipo_edificacion",FACTORES),
                        numero(msg,"superficie",True), opcion(msg,"aplica",APLICA),
                        texto(msg,"plan"), opcion(msg,"municipal",PERMISO), texto(msg,"permiso")))
        elif accion == "registrar" and rol in "BDE":
            etapa = autor if rol == "B" else texto(msg,"etapa",True)
            if not etapa.startswith("B") or not etapa[1:].isdigit() or int(etapa[1:]) < 1:
                raise ValueError("Etapa inválida (ej. B1)")
            vol = numero(msg,"volumen",True)
            masa = numero(msg,"masa_kg")
            if vol <= 0 or (masa is not None and masa <= 0):
                raise ValueError("Volumen y masa informada deben ser positivos")
            db.execute("""INSERT INTO rcd_lotes(autor,etapa,material,clase,volumen,masa_kg)
                          VALUES(?,?,?,?,?,?)""",
                       (autor,etapa,texto(msg,"material",True),opcion(msg,"clase",CLASES),vol,masa))
        elif accion == "revisar" and rol == "D":
            lote = db.execute("SELECT * FROM rcd_lotes WHERE id=?", (msg.get("id"),)).fetchone()
            if not lote:
                raise ValueError("Registro no encontrado")
            clase = opcion(msg,"clase",CLASES)
            masa = numero(msg,"masa_kg")
            if masa is not None and masa <= 0:
                raise ValueError("Masa debe ser positiva")
            destino = opcion(msg,"destino",DESTINOS)
            gestor, aut, recibo = (texto(msg,k) for k in ("gestor","autorizacion","comprobante"))
            if destino in DESTINOS[2:] and not all((gestor,aut,recibo)):
                raise ValueError("Retiro externo requiere gestor/destino, autorización y comprobante")
            if clase == "Por clasificar" and destino != "Acopio":
                raise ValueError("Clasifica antes de liberar el lote")
            if clase in CLASES[1:3] and destino == "Reutilización interna":
                raise ValueError("Residuo peligroso requiere evaluación y gestión especializada")
            db.execute("""UPDATE rcd_lotes SET clase=?,masa_kg=?,destino=?,gestor=?,
                          autorizacion=?,comprobante=?,revision='Revisado por D' WHERE id=?""",
                       (clase,masa,destino,gestor,aut,recibo,lote["id"]))
        elif accion == "costear" and rol == "C":
            cur = db.execute("UPDATE rcd_lotes SET costo_clp=?,justificacion=? WHERE id=?",
                             (numero(msg,"costo_clp",True),texto(msg,"justificacion",True),msg.get("id")))
            if not cur.rowcount:
                raise ValueError("Registro no encontrado")
        elif accion != "listar":
            raise ValueError("Acción no autorizada para el rol")
        config = db.execute("SELECT * FROM rcd_config WHERE id=1").fetchone()
        conf = dict(config) if config else {}
        filtro, parametros = ("WHERE autor=?", (autor,)) if rol == "E" else ("", ())
        filas = [dict(r) for r in db.execute("SELECT * FROM rcd_lotes "+filtro+" ORDER BY id DESC",parametros)]
        if rol == "E":
            filas = [{k:v for k,v in f.items() if k not in ("costo_clp","justificacion","autorizacion","gestor","comprobante")} for f in filas]
            return {"tipo":"RCD","filas":filas,"config":{},"resumen":{}}
        anio = date.today().year
        anual = [f for f in filas if f["fecha"].startswith(str(anio))]
        masas = {c:sum(f["masa_kg"] or 0 for f in anual if f["clase"] == c) for c in CLASES}
        volumen = sum(f["volumen"] for f in filas)
        estimado = conf["superficie"] * FACTORES[conf["tipo"]] if conf else None
        alertas = []
        if not conf or conf.get("aplica") == "Por verificar":
            alertas.append("NCh 3562: verificar contrato/RCA y aplicabilidad.")
        elif conf["aplica"] == "Exigida" and not conf["plan"]:
            alertas.append("NCh 3562: falta referencia al plan de gestión.")
        if not conf or conf.get("municipal") == "Por verificar" or (conf.get("municipal") == "Aplica" and not conf.get("permiso")):
            alertas.append("Municipalidad: revisar ordenanza y permisos de transporte/acopio en calle.")
        if masas[CLASES[0]] > 12000:
            alertas.append(f"RETC/SINADER: revisar declaración de {anio} antes del 30 de marzo de {anio+1} (DS 1, art. 25).")
        if masas["Tóxico agudo"] > 12 or masas["Peligroso"] + masas["Tóxico agudo"] > 12000:
            alertas.append("DS 148 art. 25: revisar obligación de plan de manejo de residuos peligrosos.")
        if any(f["clase"] in CLASES[1:4] and f["destino"] == "Acopio" for f in filas):
            alertas.append("Residuos peligrosos o sin clasificar: revisar segregación y gestión especializada.")
        faltantes = sum(f["masa_kg"] is None or f["clase"] == "Por clasificar" for f in anual)
        if faltantes:
            alertas.append(f"{faltantes} registros anuales sin masa o clasificación: umbrales incompletos.")
        if estimado is not None and volumen > estimado:
            alertas.append("Generación supera referencia de industria (no es un límite legal).")
        resumen = {"volumen":volumen,"estimado":estimado,"anio":anio,
                   "no_peligroso_t":masas[CLASES[0]]/1000,
                   "peligroso_kg":masas["Peligroso"]+masas["Tóxico agudo"],
                   "toxico_kg":masas["Tóxico agudo"],"pendientes":sum(f["revision"]=="Pendiente" for f in filas),
                   "costo_clp":sum(f["costo_clp"] or 0 for f in filas),
                   "valorizado_m3":sum(f["volumen"] for f in filas if f["destino"] in DESTINOS[1:3]),
                   "alertas":alertas}
        return {"tipo":"RCD","config":conf,"filas":filas,"resumen":resumen}
