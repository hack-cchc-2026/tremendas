import json
import sqlite3
from contextlib import closing
from servidor import almacen, usuarios
from comun.modelos import CartaGantt


def iniciar():
    with closing(sqlite3.connect(almacen.RUTA)) as db, db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript("""
            CREATE TABLE IF NOT EXISTS actividades(
                numero INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
                duracion INTEGER, atraso INTEGER DEFAULT 0, avance INTEGER DEFAULT 0,
                activa INTEGER DEFAULT 1);
            CREATE TABLE IF NOT EXISTS metas(
                etapa INTEGER REFERENCES actividades(numero), orden INTEGER,
                nombre TEXT, avance INTEGER CHECK(avance BETWEEN 0 AND 100),
                PRIMARY KEY(etapa, orden));
            CREATE TABLE IF NOT EXISTS reportes(
                id INTEGER PRIMARY KEY, autor TEXT, destino TEXT, tipo TEXT,
                datos TEXT NOT NULL, fecha TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS obreros(id TEXT PRIMARY KEY, datos TEXT);
        """)
        usuarios.iniciar(db)
        if not db.execute("SELECT 1 FROM actividades").fetchone():
            db.executemany("INSERT INTO actividades(numero,nombre) VALUES (?,?)",
                           [(i, f"Etapa B{i}") for i in range(1, 4)])


def registrar_objeto(autor, destino, datos):
    with closing(sqlite3.connect(almacen.RUTA)) as db, db:
        db.execute("INSERT INTO reportes(autor,destino,tipo,datos) VALUES(?,?,?,?)",
                   (autor, destino, str(datos.get("tipo", "")), json.dumps(datos)))
        if autor.startswith("E") and isinstance(datos.get("obrero"), dict):
            obrero = dict(datos["obrero"], id=autor)
            db.execute("INSERT OR REPLACE INTO obreros VALUES(?,?)", (autor, json.dumps(obrero)))


def carta(db):
    filas = []
    for n, nombre, duracion, atraso, avance in db.execute(
            "SELECT numero,nombre,duracion,atraso,avance FROM actividades WHERE activa ORDER BY numero"):
        metas = db.execute("SELECT nombre,avance FROM metas WHERE etapa=? ORDER BY orden", (n,))
        filas.append(dict(nombre=nombre, responsable=f"B{n}", duracion_estimada_dias=duracion,
                          atraso_dias=atraso, avance_manual=avance,
                          metas=[dict(nombre=m, avance=a) for m, a in metas]))
    return CartaGantt.desde_datos(filas)


def existe(ident):
    with closing(sqlite3.connect(almacen.RUTA)) as db:
        return bool(db.execute("SELECT 1 FROM actividades WHERE activa AND 'B'||numero=?",
                               (ident,)).fetchone())


def nombre_valido(nombre):
    if not isinstance(nombre, str) or not 1 <= len(nombre.strip()) <= 80:
        raise ValueError("Usa un nombre de 1 a 80 caracteres.")
    return nombre.strip()


def gestionar(autor, msg, conectados):
    accion = msg.get("accion", "leer")
    if autor != "A" and not autor.startswith("B"):
        raise ValueError("Solo dirección y procesos pueden consultar la planificación.")
    with closing(sqlite3.connect(almacen.RUTA)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if autor == "A" and accion in ("agregar", "archivar", "renombrar"):
            ultimo = db.execute("SELECT COALESCE(MAX(numero),0) FROM actividades WHERE activa").fetchone()[0]
            if accion == "agregar":
                n = ultimo + 1
                db.execute("""INSERT INTO actividades(numero,nombre) VALUES(?,?)
                              ON CONFLICT(numero) DO UPDATE SET activa=1""",
                           (n, nombre_valido(msg.get("nombre"))))
            elif accion == "archivar":
                if not ultimo or f"B{ultimo}" in conectados:
                    raise ValueError("Desconecta la última etapa antes de archivarla.")
                db.execute("UPDATE actividades SET activa=0 WHERE numero=?", (ultimo,))
            else:
                db.execute("UPDATE actividades SET nombre=? WHERE activa AND 'B'||numero=?",
                           (nombre_valido(msg.get("nombre")), msg["id"]))
        elif autor.startswith("B") and accion == "guardar":
            n = int(autor[1:])
            duracion, atraso, avance = msg["duracion"], msg["atraso"], msg["avance"]
            metas = msg["metas"]
            if not all(type(x) is int and 0 <= x <= limite for x, limite in
                       [(duracion, 9999), (atraso, 9999), (avance, 100)]):
                raise ValueError("Plazo o avance inválido.")
            if not isinstance(metas, list) or len(metas) > 200:
                raise ValueError("Máximo 200 metas.")
            db.execute("UPDATE actividades SET duracion=?, atraso=?, avance=? WHERE numero=?",
                       (duracion or None, atraso, avance, n))
            db.execute("DELETE FROM metas WHERE etapa=?", (n,))
            nombres = set()
            for orden, meta in enumerate(metas):
                nombre = nombre_valido(meta["nombre"])
                if nombre.casefold() in nombres:
                    raise ValueError("Hay dos metas con el mismo nombre.")
                nombres.add(nombre.casefold())
                if type(meta["avance"]) is not int or not 0 <= meta["avance"] <= 100:
                    raise ValueError("Avance inválido.")
                db.execute("INSERT INTO metas VALUES(?,?,?,?)", (n, orden, nombre, meta["avance"]))
        elif accion != "leer":
            raise ValueError("Operación no permitida para este agente.")
        plan = carta(db)
        return {"tipo": "PLAN", "accion": accion, "autor": autor,
                "actividades": [a.datos() for a in plan.actividades
                                if autor == "A" or a.responsable == autor]}
