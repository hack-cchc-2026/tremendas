import sqlite3
from contextlib import closing
from pathlib import Path

RUTA = Path(__file__).parent / "datos" / "tremendas.db"


def informes(autor, solicitud):
    if autor[0] not in "BCD":
        raise ValueError("Rol sin acceso a informes.")
    guardar = solicitud["tipo"] == "GUARDAR_INFORME"
    pagina = solicitud.get("pagina", 0)
    if type(pagina) is not int or not 0 <= pagina <= 1000000:
        raise ValueError("Página inválida.")
    with closing(sqlite3.connect(RUTA)) as db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS informes (
            id INTEGER PRIMARY KEY, autor TEXT NOT NULL,
            fecha TEXT DEFAULT (datetime('now','localtime')),
            titulo TEXT NOT NULL, contenido TEXT NOT NULL)""")
        if guardar:
            titulo = solicitud.get("titulo")
            contenido = solicitud.get("contenido")
            for texto, limite in ((titulo, 100), (contenido, 4000)):
                if not isinstance(texto, str) or not texto.strip() or len(texto) > limite:
                    raise ValueError("Revisa el título y el contenido (máximo 4000 caracteres).")
            db.execute("INSERT INTO informes(autor,titulo,contenido) VALUES(?,?,?)",
                       (autor, titulo.strip(), contenido.strip()))
            pagina = 0
        filas = db.execute("""SELECT * FROM informes WHERE autor=?
                              ORDER BY id DESC LIMIT 21 OFFSET ?""",
                           (autor, pagina * 20)).fetchall()
        db.commit()
    return {"tipo": "INFORMES", "lista": [dict(f) for f in filas[:20]],
            "pagina": pagina, "mas": len(filas) > 20, "guardado": guardar}
