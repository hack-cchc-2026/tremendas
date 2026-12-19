"""Consulta de evaluaciones de Prevención dirigidas a Dirección, por obra."""
import json
import sqlite3
from contextlib import closing
from servidor import almacen

GRAVEDADES = ("Por evaluar", "Leve", "Moderada", "Grave")
LIMITE = 200


def consultar(autor, obra):
    if autor != "A":
        raise ValueError("Solo Dirección puede consultar este panel.")
    if type(obra) is not int or obra < 1:
        raise ValueError("Obra inválida.")
    with closing(sqlite3.connect(almacen.RUTA)) as db:
        resultado = db.execute("SELECT nombre FROM obras WHERE id=?", (obra,)).fetchone()
        if not resultado:
            raise ValueError("Obra no disponible.")
        etapas = {f"B{n}": nombre for n, nombre in db.execute(
            "SELECT numero,nombre FROM actividades WHERE obra=?", (obra,))}
        filas = []
        for rid, fecha, contenido in db.execute(
            """SELECT id,fecha,datos FROM reportes
               WHERE autor='D' AND destino='A' AND tipo='EvaluacionSeguridad'
               ORDER BY id DESC"""):
            try:
                datos = json.loads(contenido)
                etapa = datos.get("etapa")
                if etapa not in etapas:
                    continue
                gravedad = datos.get("gravedad")
                costo = datos.get("costo_estimado")
                if gravedad not in GRAVEDADES or type(costo) is not int or costo < 0:
                    continue
                # Se exponen los campos de gestión, no nombres ni descripciones clínicas.
                fuente = "Manual" if datos.get("reporte_origen") == "Registro manual" else "Terreno / otro"
                if datos.get("demostracion") is True:
                    fuente = "Demo · " + fuente
                filas.append(dict(id=rid,fecha=fecha,etapa=etapa,nombre=etapas[etapa],
                                  gravedad=gravedad,costo=costo,fuente=fuente))
            except (ValueError, TypeError, AttributeError):
                continue
            if len(filas) == LIMITE:
                break
    return dict(tipo="PREVENCION", obra=obra, nombre=resultado[0], filas=filas, limite=LIMITE)
