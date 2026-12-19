"""Prueba sin interfaz de la nueva demostración de cuatro obras."""
import sqlite3
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from servidor import almacen, plan, obras
from demo_escenarios import sembrar, ESCENARIOS

with tempfile.TemporaryDirectory() as tmp:
    previa = almacen.RUTA
    try:
        almacen.RUTA = Path(tmp) / "demo.db"
        plan.iniciar()
        with sqlite3.connect(almacen.RUTA) as db:
            sembrar(db)
            assert db.execute("SELECT COUNT(*) FROM actividades").fetchone()[0] == 20
            assert db.execute("SELECT COUNT(*) FROM obras").fetchone()[0] == 4
            for i, esperado in enumerate((5, 25, 75, 100), 1):
                carta = plan.carta(db, i)
                assert len(carta.actividades) == 5
                assert abs(sum(a.avance for a in carta.actividades)/5 - esperado) < 0.001
                assert len({a.responsable for a in carta.actividades}) == 5
                assert all(a.duracion_estimada_dias > 0 for a in carta.actividades)
        ids = set()
        for i, (nombre, _, _, _) in enumerate(ESCENARIOS, 1):
            vista = plan.gestionar("A", {"obra": i}, [])
            assert len(vista["obras"]) == 4
            for etapa in vista["actividades"]:
                ident = etapa["responsable"]
                assert ident not in ids
                ids.add(ident)
                assert plan.gestionar(ident, {"obra": 1}, [])["obra"] == i
        assert len(ids) == 20
        assert len(obras.gestionar("0", {})["obras"]) == 4
        print("OK: 4 obras (5%,25%,75%,100%), 20 etapas, permisos e identificación de obra.")
    finally:
        almacen.RUTA = previa
