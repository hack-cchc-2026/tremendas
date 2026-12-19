"""Cuentas locales del prototipo. El servidor es el único que abre SQLite."""
import hashlib
import hmac
import os
import re
import sqlite3
from contextlib import closing
from servidor import almacen
from comun.permisos import valido

TABLA = """
CREATE TABLE usuarios(
    id INTEGER PRIMARY KEY,
    nombre TEXT, rut TEXT COLLATE NOCASE UNIQUE,
    correo TEXT COLLATE NOCASE UNIQUE,
    rol TEXT NOT NULL CHECK(rol IN ('0','A','B','C','D','E','F')),
    identificador TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    primer_ingreso INTEGER NOT NULL DEFAULT 1 CHECK(primer_ingreso IN (0,1)),
    actividad_id INTEGER REFERENCES actividades(numero),
    hora_entrada TEXT NOT NULL DEFAULT '08:00',
    hora_salida TEXT NOT NULL DEFAULT '17:00',
    activo INTEGER NOT NULL DEFAULT 1 CHECK(activo IN (0,1)),
    CHECK(hora_entrada GLOB '[0-2][0-9]:[0-5][0-9]' AND hora_entrada < '24:00'),
    CHECK(hora_salida GLOB '[0-2][0-9]:[0-5][0-9]' AND hora_salida < '24:00'),
    CHECK((rol IN ('0','A','C','D','F') AND identificador=rol) OR
          (rol IN ('B','E') AND substr(identificador,1,1)=rol AND
           substr(identificador,2) GLOB '[1-9]*' AND substr(identificador,2) NOT GLOB '*[^0-9]*'))
)"""


def hash_clave(clave, sal=None):
    sal = sal or os.urandom(16)
    resultado = hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, 600000)
    return "pbkdf2_sha256$600000$" + sal.hex() + "$" + resultado.hex()


def verificar(clave, guardado):
    if not isinstance(clave, str) or not 1 <= len(clave) <= 256:
        return False
    try:
        sal = bytes.fromhex(guardado.split("$")[2])
        return hmac.compare_digest(hash_clave(clave, sal), guardado)
    except (IndexError, ValueError, TypeError):
        return False


def iniciar(db):
    columnas = [r[1] for r in db.execute("PRAGMA table_info(usuarios)")]
    db.execute("BEGIN IMMEDIATE")
    if not columnas:
        db.execute(TABLA)
    elif "primer_ingreso" not in columnas:
        anteriores = ["id", "nombre", "rut", "rol", "identificador", "password_hash",
                      "actividad_id", "hora_entrada", "hora_salida", "activo"]
        if columnas != anteriores:
            raise ValueError("Esquema de usuarios desconocido. Se conserva la tabla original.")
        db.execute("ALTER TABLE usuarios RENAME TO usuarios_anteriores")
        db.execute(TABLA)
        campos = ", ".join(anteriores)
        db.execute(f"INSERT INTO usuarios({campos}) SELECT {campos} FROM usuarios_anteriores")
        db.execute("DROP TABLE usuarios_anteriores")
    esquema = db.execute("SELECT sql FROM sqlite_master WHERE name='usuarios'").fetchone()[0]
    if "'0'" not in esquema:
        db.execute("ALTER TABLE usuarios RENAME TO cuentas_previas")
        db.execute(TABLA)
        if "usuario" in columnas:
            db.execute("ALTER TABLE usuarios ADD COLUMN usuario TEXT COLLATE NOCASE")
        campos = [r[1] for r in db.execute("PRAGMA table_info(usuarios)")]
        if campos != [r[1] for r in db.execute("PRAGMA table_info(cuentas_previas)")]:
            raise ValueError("Esquema de cuentas inesperado")
        db.execute("INSERT INTO usuarios SELECT * FROM cuentas_previas")
        db.execute("DROP TABLE cuentas_previas")
    if not db.execute("SELECT 1 FROM usuarios WHERE identificador='F'").fetchone():
        db.execute("INSERT INTO usuarios(rol,identificador,password_hash) VALUES('F','F',?)",
                   (hash_clave("1234"),))
    if "usuario" not in columnas:
        db.execute("ALTER TABLE usuarios ADD COLUMN usuario TEXT COLLATE NOCASE")
    db.execute("UPDATE usuarios SET usuario=identificador WHERE usuario IS NULL")
    db.execute("CREATE UNIQUE INDEX IF NOT EXISTS usuario_unico ON usuarios(usuario)")


def crear(autor, solicitud):
    if autor != "F":
        raise ValueError("Solo F puede crear usuarios.")
    rol, correo, ident = (str(solicitud.get(k, "")).strip() for k in ("rol","correo","identificador"))
    correo = correo.lower()
    usuario = solicitud.get("usuario", ident)
    if not isinstance(usuario, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", usuario.strip()):
        raise ValueError("Usa entre 1 y 40 letras, números, puntos, guiones o guiones bajos.")
    usuario = usuario.strip()
    if rol not in ("0","A","B","C","D","E"):
        raise ValueError("Rol no válido.")
    anterior = ident.upper()
    ident = rol
    if len(correo) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", correo):
        raise ValueError("Revisa el correo electrónico.")
    with closing(sqlite3.connect(almacen.RUTA)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        etapa = None
        if rol == "E":
            ultimo = db.execute("""SELECT COALESCE(MAX(CAST(substr(identificador,2) AS INTEGER)),0)
                                   FROM usuarios WHERE rol='E'""").fetchone()[0]
            ident = f"E{ultimo+1}"
        if rol == "B":
            ident = "B" + str(solicitud.get("etapa", anterior[1:] if anterior.startswith("B") else ""))
            if not valido(ident):
                raise ValueError("Selecciona una etapa válida.")
            etapa = int(ident[1:])
            if not db.execute("SELECT 1 FROM actividades WHERE numero=? AND activa", (etapa,)).fetchone():
                raise ValueError("A debe activar esta etapa antes de crear la cuenta.")
        if db.execute("SELECT 1 FROM usuarios WHERE identificador=?", (ident,)).fetchone():
            raise ValueError(f"El agente {ident} ya tiene una cuenta.")
        try:
            db.execute("""INSERT INTO usuarios(usuario,rol,correo,identificador,password_hash,actividad_id)
                          VALUES(?,?,?,?,?,?)""", (usuario,rol,correo,ident,hash_clave("1234"),etapa))
        except sqlite3.IntegrityError as error:
            raise ValueError("El nombre de usuario o el correo ya está registrado.") from error
    return f"Cuenta {usuario} ({ident}) creada. Deberá cambiar la contraseña al ingresar."


def autenticar(usuario, clave, nueva=None):
    with closing(sqlite3.connect(almacen.RUTA)) as db, db:
        fila = db.execute("""SELECT password_hash,primer_ingreso,identificador FROM usuarios
                             WHERE usuario=? AND activo=1""", (usuario,)).fetchone()
        if not fila or not verificar(clave, fila[0]):
            raise ValueError("Usuario o contraseña incorrectos, o cuenta inactiva.")
        if fila[1]:
            if nueva is None:
                return False
            if not isinstance(nueva,str) or not 8 <= len(nueva.strip()) <= 256 or nueva == clave:
                raise ValueError("Usa una contraseña nueva de 8 a 256 caracteres.")
            cambio = db.execute("""UPDATE usuarios SET password_hash=?, primer_ingreso=0
                WHERE identificador=? AND password_hash=? AND primer_ingreso=1 AND activo=1""",
                (hash_clave(nueva),fila[2],fila[0]))
            if cambio.rowcount != 1:
                raise ValueError("Vuelve a iniciar sesión.")
        return fila[2]
