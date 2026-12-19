"""Escenarios ficticios de la demo; no ejecutar sobre una base real."""
import json
from servidor import plan

ETAPAS = ("Obras preliminares", "Fundaciones", "Estructura", "Instalaciones", "Terminaciones")
# Nombre, días estimados por etapa, avances, atrasos reales.
ESCENARIOS = (
    ("Edificio Los Alerces", (7, 14, 35, 28, 21), (25, 0, 0, 0, 0), (0, 0, 0, 0, 0)),
    ("Condominio Parque Norte", (10, 21, 42, 28, 28), (100, 25, 0, 0, 0), (0, 4, 0, 0, 0)),
    ("Centro Logístico Cordillera", (7, 14, 30, 21, 14), (100, 100, 100, 75, 0), (0, 0, 0, 3, 0)),
    ("Centro Comunitario La Plaza", (7, 14, 28, 21, 14), (100, 100, 100, 100, 100), (0, 0, 2, 0, 0)),
)

def etapas_demo():
    for obra, (nombre, duraciones, avances, atrasos) in enumerate(ESCENARIOS, 1):
        for i, (etapa, dias, avance, atraso) in enumerate(zip(ETAPAS, duraciones, avances, atrasos), 1):
            yield obra, nombre, (obra - 1) * len(ETAPAS) + i, etapa, dias, avance, atraso

def sembrar(db):
    """Solo una base demo recién inicializada; el llamador controla la transacción."""
    if db.execute("SELECT id,nombre FROM obras").fetchall() != [(1, "Obra principal")]:
        raise ValueError("La base no es una demo recién inicializada.")
    if db.execute("SELECT COUNT(*) FROM reportes").fetchone()[0]:
        raise ValueError("La base ya contiene reportes.")
    db.execute("UPDATE obras SET nombre=? WHERE id=1", (ESCENARIOS[0][0],))
    db.executemany("INSERT INTO obras(id,nombre) VALUES(?,?)",
                   [(i, e[0]) for i, e in enumerate(ESCENARIOS, 1) if i != 1])
    for obra, _, numero, etapa, dias, avance, atraso in etapas_demo():
        db.execute("""INSERT INTO actividades(numero,nombre,duracion,atraso,avance,activa,obra)
                      VALUES(?,?,?,?,?,1,?) ON CONFLICT(numero) DO UPDATE SET
                      nombre=excluded.nombre, duracion=excluded.duracion, atraso=excluded.atraso,
                      avance=excluded.avance, activa=1, obra=excluded.obra""",
                   (numero, etapa, dias, atraso, avance, obra))
    for i, (nombre, _, avances, _) in enumerate(ESCENARIOS, 1):
        actividades = plan.carta(db, i).actividades
        assert len(actividades) == len(ETAPAS)
        assert sum(a.avance for a in actividades) / len(actividades) == sum(avances) / len(avances)

    # Evaluaciones exclusivamente ficticias para las cuatro obras nuevas.
    ejemplos = [(1,"Por evaluar",0),(2,"Leve",150000),
                (6,"Leve",180000),(7,"Moderada",520000),(7,"Por evaluar",0),
                (8,"Grave",1200000),(10,"Leve",90000),
                (11,"Leve",100000),(14,"Moderada",450000),(15,"Por evaluar",0),
                (16,"Leve",80000),(19,"Moderada",300000)]
    for etapa, gravedad, costo in ejemplos:
        datos=dict(tipo="EvaluacionSeguridad", autor="D", etapa=f"B{etapa}",
                   gravedad=gravedad,costo_estimado=costo,reporte_origen="Registro manual",
                   descripcion="Evaluación ficticia para la demostración",demostracion=True)
        db.execute("INSERT INTO reportes(autor,destino,tipo,datos) VALUES(?,?,?,?)",
                   ("D","A","EvaluacionSeguridad",json.dumps(datos)))
