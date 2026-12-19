"""Prueba del plan diario sin interfaz ni llamadas de red."""
import json,os,tempfile
from pathlib import Path
from unittest.mock import patch
from comun.plan_diario import generar,contexto_ia,validar
from comun import ia_plan_diario
from servidor import jornadas,plan,almacen

def personal(estado="Pendiente"):
    return [dict(id=f"E{i}",oficio="Electricidad",estado=estado) for i in range(1,4)]

def tarea(nombre,prioridad,minimo=1,requerida=1,bloque="AM",lista=True,oficio="Electricidad"):
    return dict(nombre=nombre,oficio=oficio,bloque=bloque,minimo=minimo,requerida=requerida,prioridad=prioridad,lista=lista)

def rechazar(fn):
    try:fn()
    except ValueError:return
    raise AssertionError("Operación inválida aceptada")

def pruebas():
    t=[tarea("Cableado",3,2,2),tarea("Ductos",1),tarea("Pruebas",2,lista=False),tarea("Inspección",3,bloque="PM"),tarea("Hormigón",2,oficio="Hormigón")]
    base=generar(personal("Presente"),t)
    assert next(x for x in base["tareas"] if x["nombre"]=="Cableado")["asignados"]==["E1","E2"]
    assert next(x for x in base["tareas"] if x["nombre"]=="Ductos")["asignados"]==["E3"]
    p=personal("Presente");p[1]["estado"]="Ausente"
    nuevo=generar(p,t)
    assert next(x for x in nuevo["tareas"] if x["nombre"]=="Cableado")["asignados"]==["E1","E3"]
    assert next(x for x in nuevo["tareas"] if x["nombre"]=="Ductos")["asignados"]==[]
    for bloque in ("AM","PM"):
        ids=[i for x in nuevo["tareas"] if x["bloque"]==bloque for i in x["asignados"]]
        assert len(ids)==len(set(ids)) and "E2" not in ids
    assert not any(x["asignados"] for x in nuevo["tareas"] if x["nombre"] in ("Pruebas","Hormigón"))
    assert "E1" not in json.dumps(contexto_ia(nuevo)) and "Cableado" not in json.dumps(contexto_ia(nuevo))
    rechazar(lambda:validar(p,[tarea("Error",3,3,2)]))
    original=almacen.RUTA
    try:
        with tempfile.TemporaryDirectory() as tmp:
            almacen.RUTA=Path(tmp)/"demo.sqlite"
            plan.iniciar();jornadas.iniciar()
            fecha=jornadas.hoy()
            msg=dict(accion="guardar",fecha=fecha,version=0,personal=personal(),tareas=t)
            creado,_=jornadas.registrar("B1",msg);assert creado["version"]==1 and creado["plan"]["presentes"]==0
            rechazar(lambda:jornadas.registrar("B2",msg))
            rechazar(lambda:jornadas.registrar("D",msg))
            for i in range(1,4):
                r,c=jornadas.registrar(f"E{i}",dict(accion="marcar",marca="entrada"))
                assert r["confirmado"] and r["accion"]=="marcar" and len(c)==1
            assert c[0]["plan"]["presentes"]==3 and c[0]["version"]==4
            r,c=jornadas.registrar("E2",dict(accion="marcar",marca="salida"))
            assert c[0]["evento"] and c[0]["version"]==5
            assert c[0]["plan"]["presentes"]==2 and c[0]["plan"]["postergadas"]==3
            rechazar(lambda:jornadas.registrar("B1",msg))
            rechazar(lambda:jornadas.registrar("E2",dict(accion="marcar",marca="entrada")))
            estado=jornadas.registrar("E2",dict(accion="estado"))[0]
            assert estado["estado"]=="Retirado" and estado["accion"]=="estado"
            assert jornadas.registrar("B1",dict(accion="leer",fecha="2027-01-01"))[0]["version"]==0
            assert jornadas.registrar("B1",dict(accion="leer",fecha=fecha))[0]["version"]==5
    finally:almacen.RUTA=original
    class Res:
        def __enter__(self):return self
        def __exit__(self,*x):pass
        def read(self):return json.dumps(dict(status="completed",output=[dict(type="message",content=[dict(type="output_text",text="Coordinar reemplazo autorizado.")])])).encode()
    def abrir(req,timeout):
        body=json.loads(req.data);assert body["store"] is False and "E1" not in body["input"];return Res()
    with patch.dict(os.environ,{"OPENAI_API_KEY":"test-only"},clear=False):
        assert ia_plan_diario.analizar(nuevo,abrir)=="Coordinar reemplazo autorizado."
    print("OK: restricciones, ausencia, prioridades, persistencia, marcaciones, versiones, API simulada.")
if __name__=="__main__":pruebas()
