"""Plan de jornada reproducible: las propuestas no autorizan trabajos."""
import re

ESTADOS=("Pendiente","Presente","Ausente","Retirado")
BLOQUES=("AM","PM")

def cadena(x,limite=80):
    if not isinstance(x,str) or not x.strip() or len(x.strip())>limite:
        raise ValueError("Completa los campos de texto (máximo 80 caracteres).")
    return x.strip()

def validar(personal,tareas):
    if not isinstance(personal,list) or not isinstance(tareas,list) or len(personal)>60 or len(tareas)>30:
        raise ValueError("Máximo 60 trabajadores y 30 tareas por jornada.")
    p,t=[],[]
    ids=set()
    for x in personal:
        ident=cadena(x["id"],10).upper()
        if not re.fullmatch(r"E[1-9][0-9]{0,8}",ident) or ident in ids or x["estado"] not in ESTADOS:
            raise ValueError("Usa identificadores E únicos y estados válidos.")
        ids.add(ident)
        p.append(dict(id=ident,oficio=cadena(x["oficio"]),estado=x["estado"]))
    nombres=set()
    for x in tareas:
        nombre=cadena(x["nombre"])
        bloque=x["bloque"]
        if bloque not in BLOQUES or (nombre.casefold(),bloque) in nombres:
            raise ValueError("No repitas una tarea en el mismo bloque.")
        nombres.add((nombre.casefold(),bloque))
        m,r,prior=x["minimo"],x["requerida"],x["prioridad"]
        if not all(type(v) is int for v in (m,r,prior)) or not 1<=m<=r<=60 or not 1<=prior<=3 or type(x["lista"]) is not bool:
            raise ValueError("Mínimo ≤ dotación requerida; prioridad 1–3 y restricciones confirmadas.")
        t.append(dict(nombre=nombre,oficio=cadena(x["oficio"]),bloque=bloque,minimo=m,requerida=r,prioridad=prior,lista=x["lista"]))
    return p,t

def generar(personal,tareas):
    p,t=validar(personal,tareas)
    # Dos bloques sin solapamiento. Se cubren primero los mínimos de las
    # tareas prioritarias y después se completa su dotación objetivo.
    filas=[]
    for bloque in BLOQUES:
        disponibles={x["id"]:x["oficio"].casefold() for x in p if x["estado"]=="Presente"}
        orden=sorted((x for x in t if x["bloque"]==bloque),key=lambda x:(-x["prioridad"],x["minimo"],x["nombre"].casefold()))
        for x in orden:
            compatibles=sorted(i for i,o in disponibles.items() if o==x["oficio"].casefold())
            asignados=[]
            if not x["lista"]:
                estado="Bloqueada: restricciones sin liberar"
            elif len(compatibles)<x["minimo"]:
                estado="Postergar: personal competente insuficiente"
            else:
                asignados=compatibles[:x["minimo"]]
                for i in asignados:del disponibles[i]
                estado="Propuesta"
            filas.append(dict(**x,asignados=asignados,estado=estado))
        for x in (x for x in filas if x["bloque"]==bloque and x["asignados"]):
            compatibles=sorted(i for i,o in disponibles.items() if o==x["oficio"].casefold())
            extra=compatibles[:x["requerida"]-len(x["asignados"])]
            x["asignados"]+=extra
            for i in extra:del disponibles[i]
            if len(x["asignados"])<x["requerida"]:x["estado"]="Propuesta parcial: revisar rendimiento"
    return dict(presentes=sum(x["estado"]=="Presente" for x in p),
                ausentes=sum(x["estado"] in ("Ausente","Retirado") for x in p),
                pendientes=sum(x["estado"]=="Pendiente" for x in p),
                tareas=filas,postergadas=sum(not x["asignados"] for x in filas),
                brecha=sum(x["requerida"]-len(x["asignados"]) for x in filas))

def texto(plan):
    s=[f"Presentes: {plan['presentes']} | No disponibles: {plan['ausentes']} | Por confirmar: {plan['pendientes']}",
       f"Tareas sin cubrir: {plan['postergadas']} | Brecha de puestos por bloque: {plan['brecha']}"]
    for x in plan["tareas"]:
        ids=", ".join(x["asignados"]) or "Sin asignación"
        s.append(f"{x['bloque']} · Prioridad {x['prioridad']} · {x['nombre']} · {ids} ({len(x['asignados'])}/{x['requerida']}) · {x['estado']}")
    s.append("Validar en terreno competencias, liberación de frentes, materiales, permisos, descansos y Prevención. No se modifican plazos Gantt automáticamente.")
    return "\n".join(s)

def contexto_ia(plan):
    # Solo números y categorías: no exportar nombres, RUT, identificadores ni texto libre.
    return dict(presentes=plan["presentes"],ausentes=plan["ausentes"],pendientes=plan["pendientes"],
        postergadas=plan["postergadas"],brecha=plan["brecha"],
        tareas=[dict(numero=i+1,bloque=x["bloque"],prioridad=x["prioridad"],minimo=x["minimo"],
                     requerida=x["requerida"],asignada=len(x["asignados"]),liberada=x["lista"])
                for i,x in enumerate(plan["tareas"])])
