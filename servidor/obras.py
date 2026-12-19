import sqlite3
import json
from contextlib import closing
from servidor import almacen, plan


def exportar():
    # SQLite es la fuente de verdad. Rehacer las copias al iniciar también repara escrituras interrumpidas.
    for obra in gestionar("0", {})["obras"]:
        carpeta = almacen.RUTA.parent / "obras" / str(obra["id"])
        try:
            carpeta.mkdir(parents=True, exist_ok=True)
            temporal = carpeta / "obra.tmp"
            temporal.write_text(json.dumps(obra, ensure_ascii=False, indent=2), encoding="utf8")
            temporal.replace(carpeta / "obra.json")
        except OSError as error:
            print("Error al exportar obra:", error)


def gestionar(autor, msg):
    if autor != "0":
        raise ValueError("Solo dirección general puede supervisar obras.")
    accion = msg.get("accion", "leer")
    obra = msg.get("obra")
    with closing(sqlite3.connect(almacen.RUTA)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        if accion == "calificar":
            if type(obra) is not int or not db.execute("SELECT 1 FROM obras WHERE id=?", (obra,)).fetchone():
                raise ValueError("Selecciona una obra válida.")
            nota, texto = msg.get("nota"), msg.get("comentario", "")
            if type(nota) is not int or not 1 <= nota <= 7:
                raise ValueError("Selecciona una nota del 1 al 7.")
            if not isinstance(texto, str) or len(texto) > 1000:
                raise ValueError("Máximo 1000 caracteres.")
            if not db.execute("SELECT 1 FROM actividades WHERE obra=? AND activa", (obra,)).fetchone():
                raise ValueError("Asigna una etapa antes de evaluar.")
            db.execute("INSERT INTO evaluaciones(obra,nota,comentario) VALUES(?,?,?)",
                       (obra, nota, texto.strip()))
        elif accion != "leer":
            raise ValueError("Operación desconocida.")
        obras = {i: dict(id=i, nombre=n, actividades=[], historial=[])
                 for i,n in db.execute("SELECT id,nombre FROM obras ORDER BY id")}
        destino = dict(db.execute("SELECT numero,obra FROM actividades WHERE activa"))
        for a in plan.carta(db).actividades:
            obras[destino[int(a.responsable[1:])]]["actividades"].append(a.datos())
        for i,fecha,nota,texto in db.execute("""SELECT obra,datetime(fecha,'localtime'),nota,comentario
                                                FROM evaluaciones ORDER BY id DESC"""):
            obras[i]["historial"].append(dict(fecha=fecha, nota=nota, comentario=texto))
        return dict(tipo="OBRAS", accion=accion, obra=obra, obras=list(obras.values()))
