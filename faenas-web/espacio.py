import calendar
import json
from revision import trends
from datetime import date
from flask import abort, flash, redirect, render_template, request, session

STATES=("Pendiente","En curso","Resuelta")
AREAS={"prevencion":"Prevencionista de riesgos","ambiente":"Encargado de medio ambiente"}
SIZES={"pequena":"Pequeña","mediana":"Mediana","grande":"Grande"}
SCALES=("Pequeña y mediana escala","Gran escala industrial")
HELP=[
    ("¿Cómo subo varias fotos y documentos?","En Mis proyectos abre la carpeta, elige el mes y pulsa Seleccionar archivos. Usa Ctrl o Mayús para seleccionar varios. Espera a que termine la cola. Los archivos fallidos se pueden reintentar."),
    ("¿Qué hago si una foto no tiene GPS?","Busca la foto original del equipo que la capturó. Algunas aplicaciones eliminan la ubicación al compartir. Si no tienes el original, registra la limitación y consulta al responsable de la obra."),
    ("¿Cómo acredito el retiro de escombros?","Registra el despacho con fecha, unidad, destino y transportista. Conserva la guía. Para registrar recepción, adjunta y confirma el comprobante del receptor y vincúlalo al movimiento."),
    ("¿Qué significa una alerta de vencimiento?","Revisa en el original la fecha y el alcance. Si la lectura es errónea, corrige la ficha. Si corresponde renovar, crea una tarea con responsable y vencimiento."),
    ("¿La IA puede confirmar una infracción?","No. El modelo ayuda a encontrar indicios. Contrasta el documento completo, los permisos y obligaciones aplicables a tu obra y las circunstancias de terreno con el responsable ambiental."),
    ("¿Cómo corrijo un análisis o una cantidad?","En Evidencias abre Revisar o corregir datos. Para cantidades registradas, usa Editar movimiento en Residuos. Descarga de nuevo el informe después de guardar."),
    ("¿Qué hago ante un derrame o peligro inmediato?","Sigue el plan de emergencia de tu faena y avisa al responsable de terreno de inmediato. El panel no envía avisos de emergencia."),
    ("¿Cómo cambio de usuario?","Elige Cerrar sesión en la barra lateral e inicia sesión con la otra cuenta. Cada cuenta local mantiene sus propios proyectos.")
]

def alerts(con,mail):
    today=date.today()
    out=[]
    def add(row,when,title,action,link):
        delta=(when-today).days
        if delta<=30:
            out.append(dict(project=row["p"],name=row["name"],day=str(when),days=delta,title=title,action=action,link=link))
    for row in con.execute("""SELECT t.*,p.name FROM tasks t JOIN projects p ON p.id=t.p
              WHERE p.owner=? AND t.state!='Resuelta' AND t.due!=''""",(mail,)):
        add(row,date.fromisoformat(row["due"]),row["title"],"Coordinar con "+row["person"],"/tareas#t"+str(row["id"]))
    for row in con.execute("""SELECT f.id,f.p,f.m,f.filename,p.name,c.report,o.fields FROM files f
             JOIN projects p ON f.p=p.id LEFT JOIN checks c ON c.fid=f.id LEFT JOIN observations o ON o.fid=f.id
             WHERE p.owner=?""",(mail,)):
        fields=json.loads(row["fields"] or "{}") or json.loads(row["report"] or "{}").get("_fields",{})
        if fields.get("vence"):
            try:when=date.fromisoformat(fields["vence"])
            except ValueError:continue
            add(row,when,"Vigencia · "+row["filename"],"Contrastar el original y comprobar si ya hay una renovación.",f"/obra/{row['p']}?m={row['m']}#archivo-{row['id']}")
    latest=set()
    for row in con.execute("""SELECT i.*,p.name FROM inspections i JOIN projects p ON p.id=i.p
            WHERE p.owner=? AND i.m<=? ORDER BY i.m DESC""",(mail,str(today)[:7])):
        if row["p"] in latest:continue
        latest.add(row["p"])
        a=json.loads(row["answers"])
        link=f"/obra/{row['p']}?m={row['m']}#matriz"
        if a.get("start"):
            d=date.fromisoformat(a["start"])
            y,month=divmod(d.month+5,12)
            limit=date(d.year+y,month+1,min(d.day,calendar.monthrange(d.year+y,month+1)[1]))
            add(row,limit,"Revisar lote de residuos peligrosos","Plazo general de seis meses. Verificar retiro y autorizaciones especiales. DS 148, arts. 31 y 32.",link)
        if a.get("due"):add(row,date.fromisoformat(a["due"]),"Seguimiento de terreno",a.get("responsible") or "Confirmar acciones",link)
    for row in con.execute("""SELECT m.p,max(m.m) AS m,p.name FROM moves m JOIN projects p ON p.id=m.p
            WHERE p.owner=? AND m.m<=? GROUP BY m.p""",(mail,str(today)[:7])):
        totals={}
        for v in con.execute("SELECT kind,unit,sum(qty) AS total FROM moves WHERE p=? AND m=? AND stage='Generado' GROUP BY kind,unit",(row["p"],row["m"])):
            totals[(v["kind"],v["unit"]) ]={"Generado":v["total"]}
        for explanation in trends(con,row["p"],row["m"],totals):
            out.append(dict(project=row["p"],name=row["name"],day=row["m"],days=0,trend=True,title="Aumento de residuos",action=explanation,link=f"/obra/{row['p']}?m={row['m']}#residuos"))
    return sorted(out,key=lambda x:x["days"])

def install(app,db):
    with app.app_context():
        db().executescript("""
        CREATE TABLE IF NOT EXISTS profiles(mail TEXT PRIMARY KEY,person TEXT,company TEXT,position TEXT);
        CREATE TABLE IF NOT EXISTS work_area(mail TEXT PRIMARY KEY,area TEXT,size TEXT);
        CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY,p INTEGER,title TEXT,person TEXT,due TEXT,state TEXT);
        CREATE TABLE IF NOT EXISTS experience(id INTEGER PRIMARY KEY,mail TEXT,project TEXT,company TEXT,role TEXT,period TEXT);
        CREATE TABLE IF NOT EXISTS opinions(fid INTEGER PRIMARY KEY,stamp TEXT,result TEXT);
        """)
        db().execute("UPDATE opinions SET result='offline' WHERE result='pending'")
        db().commit()

    @app.context_processor
    def context():
        mail=session.get("mail")
        profile=db().execute("SELECT * FROM profiles WHERE mail=?",(mail,)).fetchone()
        area=db().execute("SELECT * FROM work_area WHERE mail=?",(mail,)).fetchone()
        return dict(profile=profile or {},area=area or {},areas=AREAS,sizes=SIZES,scales=SCALES,
                    suggested=SCALES[int(area["area"]=="ambiente")] if area else "")

    @app.route("/<section>",methods=["GET","POST"])
    def workspace(section):
        if section not in ("perfil","proyectos","tareas","alertas","ayuda"):abort(404)
        mail=session["mail"]
        con=db()
        projects=con.execute("SELECT * FROM projects WHERE owner=? ORDER BY id DESC",(mail,)).fetchall()
        f=request.form
        if request.method=="POST":
            def val(key):
                return f.get(key,"").strip()[:250]
            if section=="perfil":
                if val("area") not in AREAS or val("size") not in SIZES:
                    flash("Selecciona el área y el tamaño de la empresa.")
                    return redirect("/perfil")
                con.execute("INSERT OR REPLACE INTO work_area VALUES(?,?,?)",(mail,val("area"),val("size")))
                con.execute("INSERT OR REPLACE INTO profiles VALUES(?,?,?,?)",(mail,val("person"),val("company"),val("position") or AREAS[val("area")]))
            elif section=="proyectos" and val("project"):
                con.execute("INSERT INTO experience VALUES(NULL,?,?,?,?,?)",(mail,val("project"),val("company"),val("role"),val("period")))
            elif section=="tareas":
                if not any(str(p["id"])==val("p") for p in projects):abort(404)
                if val("state") not in STATES or not val("title") or not val("person"):abort(400)
                if val("due"):
                    try:date.fromisoformat(val("due"))
                    except ValueError:abort(400)
                values=tuple(val(k) for k in ("p","title","person","due","state"))
                if val("id"):
                    if not con.execute("""UPDATE tasks SET p=?,title=?,person=?,due=?,state=?
                            WHERE id=? AND p IN (SELECT id FROM projects WHERE owner=?)""",(*values,val("id"),mail)).rowcount:abort(404)
                else:con.execute("INSERT INTO tasks VALUES(NULL,?,?,?,?,?)",values)
            else:abort(400)
            con.commit()
            flash("Cambios guardados.")
            return redirect("/"+section)
        tasks=con.execute("""SELECT t.*,p.name FROM tasks t JOIN projects p ON t.p=p.id
                    WHERE p.owner=? ORDER BY t.state='Resuelta',t.due='',t.due,t.id DESC""",(mail,)).fetchall()
        history=con.execute("SELECT * FROM experience WHERE mail=? ORDER BY id DESC",(mail,)).fetchall()
        return render_template("espacio.html",section=section,projects=projects,tasks=tasks,states=STATES,
            history=history,help_items=HELP,alerts=alerts(con,mail) if section=="alertas" else [])
