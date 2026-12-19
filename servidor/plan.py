import json
import sqlite3
from contextlib import closing
from servidor import almacen, usuarios
from comun.modelos import CartaGantt
from comun.reprogramacion import proponer, huella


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
        db.execute("CREATE TABLE IF NOT EXISTS obras(id INTEGER PRIMARY KEY, nombre TEXT UNIQUE COLLATE NOCASE NOT NULL)")
        db.execute("INSERT OR IGNORE INTO obras VALUES(1,'Obra principal')")
        if "obra" not in [r[1] for r in db.execute("PRAGMA table_info(actividades)")]:
            db.execute("ALTER TABLE actividades ADD COLUMN obra INTEGER NOT NULL DEFAULT 1")
        if "atraso_programado" not in [r[1] for r in db.execute("PRAGMA table_info(actividades)")]:
            db.execute("ALTER TABLE actividades ADD COLUMN atraso_programado INTEGER NOT NULL DEFAULT 0")
        db.execute("""CREATE TABLE IF NOT EXISTS reprogramaciones(
            id INTEGER PRIMARY KEY, obra INTEGER NOT NULL, etapa TEXT NOT NULL,
            antes INTEGER NOT NULL, despues INTEGER NOT NULL,
            fecha TEXT DEFAULT CURRENT_TIMESTAMP)""")
        db.execute("""CREATE TABLE IF NOT EXISTS evaluaciones(
            id INTEGER PRIMARY KEY, obra INTEGER NOT NULL REFERENCES obras(id),
            nota INTEGER NOT NULL CHECK(nota BETWEEN 1 AND 7), comentario TEXT NOT NULL,
            fecha TEXT DEFAULT CURRENT_TIMESTAMP)""")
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


def carta(db, obra=None):
    filas = []
    for n, nombre, duracion, atraso, avance, programado in db.execute(
            "SELECT numero,nombre,duracion,atraso,avance,atraso_programado FROM actividades WHERE activa AND (? IS NULL OR obra=?) ORDER BY numero", (obra,obra)):
        metas = db.execute("SELECT nombre,avance FROM metas WHERE etapa=? ORDER BY orden", (n,))
        filas.append(dict(nombre=nombre, responsable=f"B{n}", duracion_estimada_dias=duracion,
                          atraso_dias=atraso, avance_manual=avance, atraso_programado_dias=programado,
                          metas=[dict(nombre=m, avance=a) for m, a in metas]))
    return CartaGantt.desde_datos(filas)


def obra_de_etapa(etapa):
    with closing(sqlite3.connect(almacen.RUTA)) as db:
        fila = db.execute("SELECT obra FROM actividades WHERE 'B'||numero=?", (etapa,)).fetchone()
        return fila[0] if fila else None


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
    if autor == "C" and accion == "leer_costos":
        etapa = msg.get("etapa")
        if type(etapa) is not int or not 1 <= etapa <= 999999999:
            raise ValueError("Etapa inválida.")
        with closing(sqlite3.connect(almacen.RUTA)) as db:
            fila = db.execute("""SELECT a.obra,o.nombre FROM actividades a JOIN obras o ON o.id=a.obra
                                 WHERE a.numero=? AND a.activa""", (etapa,)).fetchone()
            if not fila:
                raise ValueError("Etapa no disponible en Gantt.")
            actividad = next(a for a in carta(db, fila[0]).actividades if a.responsable == f"B{etapa}")
            return dict(tipo="PLAN", accion="leer", alcance="costos", etapa=etapa, obra=fila[0],
                        obra_nombre=fila[1], nombre=actividad.nombre, avance=actividad.avance,
                        atraso_real=actividad.atraso_dias, atraso_total=actividad.atraso_proyectado,
                        atraso_adicional=max(0,actividad.atraso_proyectado-actividad.atraso_dias) if actividad.avance<100 else 0)
    if autor != "A" and not autor.startswith("B"):
        raise ValueError("Solo dirección y procesos pueden consultar la planificación.")
    with closing(sqlite3.connect(almacen.RUTA)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if autor == "A":
            obra = msg.get("obra", 1)
            if accion == "crear_obra":
                nombre = nombre_valido(msg.get("nombre"))
                if db.execute("SELECT 1 FROM obras WHERE nombre=?", (nombre,)).fetchone():
                    raise ValueError("Ya existe una obra con ese nombre.")
                obra = db.execute("INSERT INTO obras(nombre) VALUES(?)", (nombre,)).lastrowid
            if type(obra) is not int or not db.execute("SELECT 1 FROM obras WHERE id=?", (obra,)).fetchone():
                raise ValueError("Obra desconocida.")
        else:
            fila = db.execute("SELECT obra FROM actividades WHERE numero=? AND activa", (int(autor[1:]),)).fetchone()
            if not fila:
                raise ValueError("Etapa inactiva.")
            obra = fila[0]
        if autor == "A" and accion in ("agregar", "archivar", "renombrar"):
            ultimo = db.execute("SELECT COALESCE(MAX(numero),0) FROM actividades WHERE activa AND obra=?", (obra,)).fetchone()[0]
            if accion == "agregar":
                archivada = db.execute("SELECT MIN(numero) FROM actividades WHERE obra=? AND NOT activa", (obra,)).fetchone()[0]
                n = archivada or db.execute("SELECT COALESCE(MAX(numero),0)+1 FROM actividades").fetchone()[0]
                db.execute("""INSERT INTO actividades(numero,nombre,obra) VALUES(?,?,?)
                              ON CONFLICT(numero) DO UPDATE SET activa=1""",
                           (n, nombre_valido(msg.get("nombre")), obra))
            elif accion == "archivar":
                if not ultimo or f"B{ultimo}" in conectados:
                    raise ValueError("Desconecta la última etapa antes de archivarla.")
                db.execute("UPDATE actividades SET activa=0 WHERE numero=?", (ultimo,))
            else:
                if not db.execute("UPDATE actividades SET nombre=? WHERE activa AND obra=? AND 'B'||numero=?",
                           (nombre_valido(msg.get("nombre")), obra, msg["id"])).rowcount:
                    raise ValueError("La etapa no pertenece a esta obra.")
        elif autor == "A" and accion == "reprogramar":
            vigente = carta(db, obra)
            if msg.get("huella") != huella(vigente):
                raise ValueError("La Gantt cambió. Actualiza la propuesta antes de aprobar.")
            propuesta = proponer(vigente, msg.get("etapa"), msg.get("atraso_total"))
            etapa = propuesta["etapa"]
            anterior = next(a.atraso_proyectado for a in vigente.actividades if a.responsable == etapa)
            db.execute("UPDATE actividades SET atraso_programado=? WHERE activa AND obra=? AND 'B'||numero=?",
                       (propuesta["atraso_total"], obra, etapa))
            db.execute("INSERT INTO reprogramaciones(obra,etapa,antes,despues) VALUES(?,?,?,?)",
                       (obra, etapa, anterior, propuesta["atraso_total"]))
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
        elif accion != "leer" and not (autor == "A" and accion == "crear_obra"):
            raise ValueError("Operación no permitida para este agente.")
        plan = carta(db, obra)
        opciones = [dict(id=i,nombre=n) for i,n in db.execute("SELECT id,nombre FROM obras ORDER BY id")] if autor=="A" else []
        return {"tipo": "PLAN", "obra": obra, "obras": opciones, "accion": accion, "autor": autor,
                "actividades": [a.datos() for a in plan.actividades
                                if autor == "A" or a.responsable == autor]}
