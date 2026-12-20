from datetime import date
import io,json,re,secrets
from flask import request,session,abort,redirect,render_template,flash,send_file
from werkzeug.security import generate_password_hash,check_password_hash
import ambiente, espacio

FOLDERS=["Residuos y bodegas","Transporte","Aire y polvo","Ruido y vibraciones","Emergencias","Otros controles","Por revisar"]

PATTERNS={
    "Transporte":r"truck|lorry|trailer|tanker",
    "Residuos y bodegas":r"rubble|demolition debris|construction debris|garbage|trash|dumpster|waste|recycling|debris pile",
    "Aire y polvo":r"dust cloud|cloud of dust|airborne dust|dust suppression",
    "Ruido y vibraciones":r"noise barrier|sound barrier|acoustic screen|sound level meter",
    "Emergencias":r"fire extinguisher|emergency exit|first aid kit|assembly point"
}

def topics(text):
    words=text.lower().split(".")[0:2]
    return {name for name,pattern in PATTERNS.items() if any(
        re.search(r"\b(?:"+pattern+r")s?\b",line)
        and not re.search(r"\b(no|not|without|possibly|maybe|unclear|might)\b",line)
        for line in words)}

def classify_topics(photo):
    try:
        first=ambiente.ollama("Describe visible objects, materials and conditions in one short sentence. Do not infer hidden details.",photo,limit=65)
        candidates=topics(first)
        if not candidates:return []
        second=ambiente.ollama("Describe this photo.",photo,limit=90)
        return sorted(candidates & topics(second))
    except Exception:
        return []

def archive(con,fid,labels):
    if not labels:return
    con.execute("""INSERT OR IGNORE INTO field_topics(fid,topics)
        SELECT fid,? FROM fieldlog WHERE fid=? AND reviewed=0""",(json.dumps(labels),fid))

def folders(item):
    if item["state"]=="Prueba":return ["Por revisar"]
    groups=set(item.get("topics",[]))
    for k in item["links"]:
        n=k.split("-")[0]
        if n in ("10","11","12","13","40") or (not n.isdigit() and k!="Otra evidencia"):groups.add(FOLDERS[0])
        elif n in ("16","17","26"):groups.add(FOLDERS[1])
        elif n=="18":groups.add(FOLDERS[2])
        elif n in ("19","20","21","22","23"):groups.add(FOLDERS[3])
        elif n in ("37","38","39","41","42","43"):groups.add(FOLDERS[4])
        else:groups.add(FOLDERS[5])
    if item["alert"] and not item["closure"] or not groups:groups.add(FOLDERS[6])
    return sorted(groups)

def matrix_for(con,work,template):
    if work['scale']==espacio.SCALES[0]:return []
    if work["name"].strip().casefold()=="torres norte":
        return template
    source=con.execute("SELECT id,name,doc FROM rca_docs WHERE p=? ORDER BY id DESC LIMIT 1",(work["id"],)).fetchone()
    if not source:return []
    result=[]
    for i,r in enumerate(json.loads(source["doc"])["rows"]):
        if r["state"]=="No aplica":continue
        result.append(dict(id=1000000*source["id"]+i,title=r["topic"],desc=r["quote"],
            ref=source["name"]+" · "+str(r["source"]),items=[r["proof"]]))
    return result

def photo_labels(rows):
    return {f"{r['id']}-{i}":r['title']+" · "+t for r in rows for i,t in enumerate(r["items"]) if "foto" in t.lower()}

def classify(photo,visual):
    keys=list(visual)
    prompt="Classify the main visible subject. Reply with a single number. 0 unknown or ambiguous. "+" ".join(f"{i} {visual[k]}." for i,k in enumerate(keys,1))
    try:
        out=ambiente.ollama(prompt,photo).strip(" .")
        if not out.isdigit() or not 1<=int(out)<=len(keys):return "",False
        key=keys[int(out)-1]
        verify=ambiente.ollama("Is this clearly visible: "+visual[key]+"? Answer yes or no. If uncertain answer no.",photo)
        return key,verify.lower().strip(" .")=="yes"
    except Exception:return "",False

def finish(con,fid,work,template,key,verified,photo_state,cover,material,hazard=False):
    row=con.execute("SELECT * FROM files WHERE id=? AND p=?",(fid,work["id"])).fetchone()
    if not row:return
    options=photo_labels(matrix_for(con,work,template))
    linked=[key] if key in options else []
    truck=key in ("16-1","18-2","26-0")
    if truck and key in options:linked=["16-1","18-2","26-0"]
    if key in ("19-2","20-0") and key in options:linked=["19-2","20-0"]
    original=con.execute("SELECT parent FROM fieldlog WHERE fid=?",(fid,)).fetchone()[0] is None
    alert=cover in ("Carga expuesta","Cubierta parcial") or hazard or (
        original and material=="Escombros" and cover=="No verificable")
    if not linked and key and not key[0].isdigit():linked=[key]
    consistent=(truck and cover=="Cubierta visible") or (material==key and key in ("Madera","Escombros","Metales"))
    high=bool(verified and consistent and linked and row["gps"] and row["taken"] and row["taken"][:7].replace(":","-")==row["m"] and not alert and photo_state!="Sin IA")
    level="Alta" if high else "Media" if key and verified else "Baja"
    reason="Dos consultas visuales y la revisión de carga coinciden. Hay fecha y GPS." if high else "Revisión humana necesaria. Falta corroboración visual, fecha o GPS, o hay un posible riesgo."
    proposal=linked[0] if linked else ""
    con.execute("""UPDATE fieldlog SET confidence=?,reason=?,proposed=?,alert=?,links=?,folder=? WHERE fid=? AND reviewed=0""",
        (level,reason,json.dumps(linked),int(alert),json.dumps(linked if high else []),key or "",fid))
    if not row["confirmed"] and not con.execute("SELECT reviewed FROM fieldlog WHERE fid=?",(fid,)).fetchone()[0]:
        con.execute("UPDATE files SET tag=?,confirmed=? WHERE id=?",(proposal,int(high),fid))
    if hazard:con.execute("UPDATE observations SET signal='roof' WHERE fid=?",(fid,))

def install(app,db,template,waste,visual):
    with app.app_context():
        db().executescript("""
          CREATE TABLE IF NOT EXISTS field_topics(fid INTEGER PRIMARY KEY,topics TEXT);
          CREATE TABLE IF NOT EXISTS field_actions(fid INTEGER PRIMARY KEY,task TEXT,due TEXT,returned INTEGER DEFAULT 0);
          CREATE TABLE IF NOT EXISTS voice_notes(fid INTEGER PRIMARY KEY,clip BLOB);
          CREATE TABLE IF NOT EXISTS workers(mail TEXT PRIMARY KEY,name TEXT,pwd TEXT);
          CREATE TABLE IF NOT EXISTS members(p INTEGER,mail TEXT,PRIMARY KEY(p,mail));
          CREATE TABLE IF NOT EXISTS fieldlog(fid INTEGER PRIMARY KEY,p INTEGER,author TEXT,parent INTEGER,note TEXT,
            confidence TEXT DEFAULT 'Pendiente',reason TEXT DEFAULT '',proposed TEXT DEFAULT '[]',alert INTEGER DEFAULT 0,
            links TEXT DEFAULT '[]',folder TEXT DEFAULT '',reviewed INTEGER DEFAULT 0,closure TEXT DEFAULT '',resolution TEXT DEFAULT '');
        """)
    def owner(p):
        work=db().execute("SELECT * FROM projects WHERE id=? AND owner=?",(p,session.get("mail"))).fetchone()
        if not work:abort(404)
        return work

    @app.route("/movil",methods=["GET","POST"])
    def mobile():
        con=db()
        f=request.form
        mail=session.get("worker")
        if request.method=="POST":
            action=f["action"]
            if action=="logout":
                session.pop("worker",None)
                return redirect("/movil")
            if action in ("register","login"):
                email=f["email"].strip().lower()
                w=con.execute("SELECT * FROM workers WHERE mail=?",(email,)).fetchone()
                if action=="register":
                    project=con.execute("SELECT p FROM fieldkeys WHERE code=?",(f["code"].strip().upper(),)).fetchone()
                    if not project or w or len(f["pwd"])<8 or not f["name"].strip() or not re.fullmatch(r"[^@\s]+@[^@\s]+",email):
                        flash("Revisa el código, el nombre y el correo. Si ya tienes cuenta, inicia sesión.")
                        return redirect("/movil?alta=1")
                    con.execute("INSERT INTO workers VALUES(?,?,?)",(email,f["name"].strip()[:80],generate_password_hash(f["pwd"])))
                    con.execute("INSERT INTO members VALUES(?,?)",(project[0],email))
                    con.commit()
                elif not w or not check_password_hash(w["pwd"],f["pwd"]):
                    flash("Correo o contraseña incorrectos.")
                    return redirect("/movil")
                session.pop("mail",None)
                session["worker"]=email
                return redirect("/movil")
            if mail and action=="join":
                project=con.execute("SELECT p FROM fieldkeys WHERE code=?",(f["code"].strip().upper(),)).fetchone()
                if project:
                    con.execute("INSERT OR IGNORE INTO members VALUES(?,?)",(project[0],mail))
                    con.commit()
                else:flash("Invitación no válida.")
                return redirect("/movil")
            abort(403)
        projects=con.execute("SELECT projects.* FROM projects JOIN members ON projects.id=members.p WHERE members.mail=?",(mail,)).fetchall()
        worker=con.execute("SELECT name FROM workers WHERE mail=?",(mail,)).fetchone()
        return render_template("movil.html",worker=worker,projects=projects)

    @app.get("/foto-equipo/<int:fid>")
    def photo_team(fid):
        file=db().execute("""SELECT f.filename,f.data FROM files f JOIN fieldlog l ON f.id=l.fid
        JOIN members m ON m.p=f.p AND l.author=m.mail WHERE f.id=? AND m.mail=?""",(fid,session.get("worker"))).fetchone()
        if not file:abort(404)
        return send_file(io.BytesIO(file["data"]),download_name=file["filename"])

    @app.get("/voz/<int:fid>")
    def voice_note(fid):
        clip=db().execute("""SELECT clip FROM voice_notes v JOIN fieldlog l ON l.fid=v.fid
            JOIN projects p ON p.id=l.p WHERE v.fid=? AND (p.owner=? OR (l.author=? AND EXISTS
            (SELECT 1 FROM members WHERE p=l.p AND mail=l.author)))""",(fid,session.get("mail"),session.get("worker"))).fetchone()
        if not clip:abort(404)
        return send_file(io.BytesIO(clip[0]),mimetype="audio/webm")

    @app.route("/equipo/<int:p>",methods=["GET","POST"])
    def team(p):
        work=owner(p)
        con=db()
        if request.method=="POST":
            con.execute("DELETE FROM members WHERE p=? AND mail=?",(p,request.form["remove"]))
            con.commit()
            return redirect(request.path)
        return render_template("equipo.html",work=work,key=con.execute("SELECT code FROM fieldkeys WHERE p=?",(p,)).fetchone(),
            members=con.execute("SELECT w.mail,w.name FROM workers w JOIN members m ON w.mail=m.mail WHERE p=?",(p,)).fetchall())

    @app.route("/bandeja/<int:p>",methods=["GET","POST"])
    def inbox(p):
        con=db()
        work=owner(p)
        if request.method=="GET" and request.args.get("version"):
            records=con.execute("SELECT l.fid,c.state FROM fieldlog l JOIN captures c USING(fid) WHERE l.p=? ORDER BY l.fid DESC",(p,)).fetchall()
            return {"ids":[r[0] for r in records],"done":sum(r[1]!="Pendiente" for r in records)}
        rows=matrix_for(con,work,template)
        options=photo_labels(rows)
        for r in rows:
            if r["id"]>=1000000:options[f"{r['id']}-0"]=r["title"]+" · "+r["desc"][:120]
        options.update({k:k for k in waste+["Otra evidencia"]})
        if request.method=="POST":
            f=request.form
            item=con.execute("SELECT l.*,c.state FROM fieldlog l JOIN captures c USING(fid) WHERE l.p=? AND l.fid=?",(p,f["fid"])).fetchone()
            if not item or item["state"] in ("Prueba","Pendiente"):abort(400)
            if f["action"] in ("assign","return"):
                task=f.get("task","").strip()[:500]
                due=f.get("due","")
                try:date.fromisoformat(due)
                except ValueError:abort(400)
                if not task:abort(400)
                returning=f["action"]=="return"
                if returning!=bool(item["parent"]):abort(400)
                root=item["parent"] or item["fid"]
                if returning and not latest_correction(con,root,item["fid"]):abort(409)
                if not con.execute("UPDATE fieldlog SET alert=1 WHERE p=? AND fid=? AND closure='' AND parent IS NULL",(p,root)).rowcount:abort(409)
                con.execute("""INSERT INTO field_actions VALUES(?,?,?,?)
                    ON CONFLICT(fid) DO UPDATE SET task=excluded.task,due=excluded.due,
                    returned=max(field_actions.returned,excluded.returned)""",(root,task,due,item["fid"] if returning else 0))
                con.commit()
                return redirect(request.path+"#f"+str(root))
            if f["action"]=="folders":
                names=list(dict.fromkeys(f.getlist("folders")))
                if not names or not set(names)<=set(FOLDERS):abort(400)
                con.execute("INSERT OR REPLACE INTO field_topics VALUES(?,?)",(item["fid"],json.dumps({"manual":names})))
                con.commit()
                return redirect(request.path+"#f"+str(item["fid"]))
            if f["action"]=="review":
                links=list(dict.fromkeys(f.getlist("links")))
                if not links or not set(links)<=options.keys():abort(400)
                con.execute("UPDATE fieldlog SET reviewed=1,links=?,resolution=? WHERE fid=?",(json.dumps(links),f["reason"][:500],item["fid"]))
                con.execute("UPDATE files SET confirmed=1,tag=? WHERE id=?",(links[0],item["fid"]))
            elif f["action"]=="close":
                if not item["parent"] or not f["reason"].strip():abort(400)
                if not latest_correction(con,item["parent"],item["fid"]):abort(409)
                if item["alert"]:
                    flash("La nueva foto tiene una alerta. Solicita otra corrección.")
                    return redirect(request.path)
                con.execute("UPDATE fieldlog SET closure=? WHERE p=? AND fid=? AND closure=''",(f"Validado con foto #{item['fid']} · {session['mail']} · {f['reason'][:500]}",p,item["parent"]))
            con.commit()
            return redirect(request.path)
        items=history(con,p)
        allnames={**{f"{r['id']}-{i}":r["title"]+" · "+t for r in template for i,t in enumerate(r["items"])},**options}
        return render_template("bandeja.html",work=work,items=items,options=options,visual=visual,allnames=allnames,
            folders={folder:sum(folder in i["folders"] for i in items) for folder in FOLDERS},
            references={f"{r['id']}-{i}":r["ref"] for r in rows for i in range(len(r["items"]))})

def latest_correction(con,root,fid):
    return con.execute("""SELECT 1 FROM fieldlog l LEFT JOIN field_actions a ON a.fid=l.fid
        WHERE l.fid=? AND l.closure='' AND ? > coalesce(a.returned,0)
        AND ?=(SELECT max(fid) FROM fieldlog WHERE parent=l.fid)""",(root,fid,fid)).fetchone()

def history(con,p,author=None):
    records=con.execute("""SELECT l.*,t.topics,a.task,a.due,coalesce(a.returned,0) AS returned,(SELECT signal FROM observations WHERE fid=l.fid) AS signal,c.worker,c.uploaded,c.origin,c.state,c.cover,c.material,c.plate,f.taken,f.m,
        EXISTS(SELECT 1 FROM voice_notes WHERE fid=l.fid) AS audio,
        (SELECT closure FROM fieldlog WHERE fid=l.parent) AS parent_closed
        FROM fieldlog l JOIN captures c USING(fid) LEFT JOIN field_actions a USING(fid) LEFT JOIN field_topics t USING(fid) JOIN files f ON f.id=l.fid WHERE l.p=? AND (? IS NULL OR l.author=?)
        ORDER BY l.fid DESC""",(p,author,author)).fetchall()
    items=[]
    for r in records:
        item=dict(r)
        for k in ("links","proposed"):item[k]=json.loads(item[k])
        item["topics"]=json.loads(item["topics"] or "[]")
        item["manual_folders"]=item["topics"].get("manual",[]) if isinstance(item["topics"],dict) else []
        if item["manual_folders"]:item["topics"]=[]
        if item["topics"]:
            item["confidence"]="Alta"
            item["reason"]="Dos descripciones del modelo coinciden en la categoría. La ubicación, la fecha y el cumplimiento se revisan por separado."
        item["folders"]=folders(item)
        if item["manual_folders"]:
            item["folders"]=list(item["manual_folders"])
            if item["alert"] and not item["closure"] and FOLDERS[-1] not in item["folders"]:item["folders"].append(FOLDERS[-1])
            item["confidence"]="Manual"
            item["reason"]="Carpetas seleccionadas por oficina."
        items.append(item)
    latest={}
    for i in items:
        if i["parent"]:latest.setdefault(i["parent"],i)
    for i in items:
        child=latest.get(i["fid"])
        pending=child and child["fid"]>i["returned"]
        i["status"]="Resuelta" if i["closure"] else "En revisión" if pending else "Pendiente"
        i["current"]=bool(i["parent"] and latest_correction(con,i["parent"],i["fid"]))
        i["correction_id"]=child["fid"] if pending else None
        i["late"]=bool(i["due"] and i["due"]<date.today().isoformat() and not i["closure"])
        if i["signal"]=="roof":
            title="Revisar almacenamiento"
            steps=["Avisa al encargado y confirma el contenido de los recipientes.","Solicita la revisión de la protección del lugar. No manipules los recipientes.","Desde un lugar seguro, registra una vista del sitio protegido."]
        elif i["cover"] in ("Carga expuesta","Cubierta parcial") or i["material"]=="Escombros":
            title="Verificar cobertura de la carga"
            steps=["Confirma el material y avisa al responsable del traslado.","Si corresponde, solicita que cubran y aseguren la carga antes de salir.","Desde un lugar seguro, fotografía la carga completa y los bordes de la cubierta."]
        else:
            title="Revisión solicitada por oficina"
            steps=["Revisa la indicación con el encargado.","Registra una foto clara del resultado desde un lugar seguro."]
        i.update(action_title=title,steps=steps)
    return items
