"""Jornadas versionadas por etapa y fecha; marcaciones autenticadas de E."""
from datetime import date,datetime
from zoneinfo import ZoneInfo
from contextlib import closing
import json,sqlite3
from servidor import almacen
from comun.plan_diario import validar,generar

def hoy():
    return datetime.now(ZoneInfo("America/Santiago")).date().isoformat()

def iniciar():
    with closing(sqlite3.connect(almacen.RUTA)) as db,db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS jornadas(
            etapa INTEGER NOT NULL, fecha TEXT NOT NULL, version INTEGER NOT NULL,
            personal TEXT NOT NULL, tareas TEXT NOT NULL, PRIMARY KEY(etapa,fecha));
        CREATE TABLE IF NOT EXISTS asistencia_diaria(
            trabajador TEXT NOT NULL, fecha TEXT NOT NULL, estado TEXT NOT NULL,
            entrada TEXT, salida TEXT, PRIMARY KEY(trabajador,fecha));
        """)

def leer(db,etapa,fecha):
    r=db.execute("SELECT version,personal,tareas FROM jornadas WHERE etapa=? AND fecha=?",(etapa,fecha)).fetchone()
    v,p,t=(r[0],json.loads(r[1]),json.loads(r[2])) if r else (0,[],[])
    a=db.execute("SELECT nombre,avance FROM actividades WHERE numero=? AND activa",(etapa,)).fetchone()
    if not a:raise ValueError("Etapa inactiva.")
    metas=[m[0] for m in db.execute("SELECT nombre FROM metas WHERE etapa=? AND avance<100 ORDER BY orden",(etapa,))]
    return dict(tipo="JORNADA",fecha=fecha,version=v,personal=p,tareas=t,plan=generar(p,t),etapa=f"B{etapa}",nombre=a[0],metas=metas)

def registrar(autor,msg):
    """Devuelve respuesta y lista de jornadas que deben notificarse."""
    accion=msg.get("accion")
    with closing(sqlite3.connect(almacen.RUTA)) as db,db:
        db.execute("BEGIN IMMEDIATE")
        if autor.startswith("E") and accion in ("marcar","estado"):
            fecha=hoy()
            previo=db.execute("SELECT estado,entrada,salida FROM asistencia_diaria WHERE trabajador=? AND fecha=?",(autor,fecha)).fetchone()
            if accion=="estado":
                return dict(tipo="JORNADA",accion="estado",confirmado=True,fecha=fecha,estado=previo[0] if previo else "Pendiente",entrada=previo[1] if previo else None,salida=previo[2] if previo else None),[]
            tipo=msg.get("marca")
            if tipo not in ("entrada","salida"):raise ValueError("Marcación inválida.")
            if tipo=="salida" and (not previo or previo[0]!="Presente"):raise ValueError("Registra primero la entrada.")
            if tipo=="entrada" and previo:raise ValueError("Ya registraste una entrada hoy.")
            estado="Presente" if tipo=="entrada" else "Retirado"
            marca=datetime.now(ZoneInfo("America/Santiago")).replace(tzinfo=None,second=0,microsecond=0).isoformat()
            entrada,salida=(marca,None) if tipo=="entrada" else (previo[1],marca)
            db.execute("INSERT INTO asistencia_diaria VALUES(?,?,?,?,?) ON CONFLICT(trabajador,fecha) DO UPDATE SET estado=excluded.estado,salida=excluded.salida",(autor,fecha,estado,entrada,salida))
            cambios=[]
            for etapa,p in db.execute("SELECT etapa,personal FROM jornadas WHERE fecha=?",(fecha,)).fetchall():
                personal=json.loads(p)
                if not any(x["id"]==autor for x in personal):continue
                for x in personal:
                    if x["id"]==autor:x["estado"]=estado
                db.execute("UPDATE jornadas SET personal=?,version=version+1 WHERE etapa=? AND fecha=?",(json.dumps(personal),etapa,fecha))
                try:cambios.append(dict(leer(db,etapa,fecha),evento=True))
                except ValueError:pass
            return dict(tipo="JORNADA",accion="marcar",confirmado=True,fecha=fecha,estado=estado,entrada=entrada,salida=salida),cambios
        if not autor.startswith("B"):raise ValueError("Operación de jornada no permitida.")
        etapa=int(autor[1:])
        fecha=msg.get("fecha",hoy())
        if not isinstance(fecha,str):raise ValueError("Fecha inválida.")
        try:
            if date.fromisoformat(fecha).isoformat()!=fecha:raise ValueError()
        except ValueError:raise ValueError("Fecha inválida.") from None
        actual=leer(db,etapa,fecha)
        if accion=="leer":return dict(actual,accion="leer"),[]
        if accion!="guardar":raise ValueError("Operación inválida.")
        if type(msg.get("version")) is not int or msg["version"]!=actual["version"]:
            raise ValueError("La asistencia cambió. Actualiza la jornada antes de guardar.")
        personal,tareas=validar(msg["personal"],msg["tareas"])
        ids={x["id"] for x in personal}
        for (p,) in db.execute("SELECT personal FROM jornadas WHERE fecha=? AND etapa<>?",(fecha,etapa)):
            if ids.intersection(x["id"] for x in json.loads(p)):
                raise ValueError("Un trabajador ya está programado en otra etapa ese día.")
        # Si se agrega un trabajador ya marcado, recuperar su asistencia.
        anteriores={x["id"] for x in actual["personal"]}
        for x in personal:
            if x["id"] not in anteriores and x["estado"]=="Pendiente":
                marca=db.execute("SELECT estado FROM asistencia_diaria WHERE trabajador=? AND fecha=?",(x["id"],fecha)).fetchone()
                if marca:x["estado"]=marca[0]
        db.execute("INSERT INTO jornadas VALUES(?,?,?,?,?) ON CONFLICT(etapa,fecha) DO UPDATE SET version=excluded.version,personal=excluded.personal,tareas=excluded.tareas",
                   (etapa,fecha,actual["version"]+1,json.dumps(personal),json.dumps(tareas)))
        return dict(leer(db,etapa,fecha),accion="guardar"),[]
