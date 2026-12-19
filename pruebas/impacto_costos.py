"""Pruebas sin Qt ni proveedor externo: python -m pruebas.impacto_costos."""
import tempfile
import sqlite3
from pathlib import Path
from comun.impacto_costos import calcular, texto
from servidor import plan, almacen

def caso(**cambios):
    datos = dict(presupuesto=100_000_000,gasto=40_000_000,pendiente=63_000_000,
                 dias_reales=4,dias_futuros=3,mano_obra=250_000,equipos=150_000,generales=100_000,
                 materiales=[dict(nombre="Acero / kg",real=50,futuro=40,precio=12_000)],
                 evitar_atraso=60,evitar_merma=50,implementar=200_000)
    datos.update(cambios)
    return calcular(**datos)

def invalido(**cambios):
    try:
        caso(**cambios)
    except ValueError:
        return
    raise AssertionError("Se aceptaron datos inválidos")

def pruebas():
    r=caso()
    assert r["costo_dia"]==500_000
    assert r["perdida_real"]==2_600_000
    assert r["perdida_futura"]==1_980_000
    assert r["final_base"]==104_980_000 and r["exceso_base"]==4_980_000
    assert r["ahorro_neto"]==940_000 and r["final_medida"]==104_040_000
    assert r["exceso_medida"]==4_040_000
    assert "$940.000" in texto(r,1)
    cerrado=caso(gasto=105_000_000,pendiente=0,dias_futuros=0,materiales=[],implementar=0)
    assert cerrado["final_base"]==105_000_000 and cerrado["ahorro_neto"]==0
    inicial=caso(gasto=0,dias_reales=0,materiales=[],pendiente=100_000_000,implementar=0)
    assert inicial["perdida_real"]==0 and inicial["final_base"]==101_500_000
    invalido(gasto=1)
    invalido(presupuesto=0)
    invalido(pendiente=-1)
    invalido(mano_obra=0,equipos=0,generales=0)
    invalido(materiales=[dict(nombre="Cemento",real="NaN",futuro=0,precio=10)])
    invalido(materiales=[dict(nombre="Cemento",real="0.0001",futuro=0,precio=10)])
    original=almacen.RUTA
    try:
        with tempfile.TemporaryDirectory() as tmp:
            almacen.RUTA=Path(tmp)/"pruebas.sqlite"
            plan.iniciar()
            with sqlite3.connect(almacen.RUTA) as db:
                db.execute("UPDATE actividades SET atraso=4,atraso_programado=7,avance=25 WHERE numero=1")
            consulta=dict(accion="leer_costos",etapa=1)
            g=plan.gestionar("C",consulta,set())
            assert g["atraso_real"]==4 and g["atraso_adicional"]==3 and g["avance"]==25
            for rol,msg in (("C",dict(accion="guardar",etapa=1)),("D",consulta)):
                try: plan.gestionar(rol,msg,set())
                except ValueError: pass
                else: raise AssertionError("Permiso incorrecto")
            with sqlite3.connect(almacen.RUTA) as db:
                db.execute("UPDATE actividades SET avance=100 WHERE numero=1")
            assert plan.gestionar("C",consulta,set())["atraso_adicional"]==0
    finally:
        almacen.RUTA=original
    print("OK: impacto económico, validaciones, Gantt y permisos.")

if __name__=="__main__":
    pruebas()
