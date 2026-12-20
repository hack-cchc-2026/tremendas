import json,re,secrets,hashlib
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from flask import request,session,render_template,redirect,abort,flash
from werkzeug.utils import secure_filename
import ambiente
import equipo,rag

POOL=ThreadPoolExecutor(max_workers=1)
TEST={
'f7e1ac84072cc80bd12cdb3914707d6ca629e0bc17f3e8d27364f0ea5d6e7ff7',
'0d279e198306f4f2b785dcd18a86f536a2196063b4fb037ef6286ee996e23192',
'499b25b411db1254f566bf2b202a2d635752ddc1aefb05cd5d965891ed2abeec'}
COVERS=['No verificable','Carga expuesta','Cubierta parcial','Cubierta visible']
MATERIALS=['Sin identificar','Escombros','Madera','Metales','Plásticos','Mixtos','Otros']
def digest(data):return hashlib.sha256(data).hexdigest()
def visual(photo,progress=lambda value:None):
    def ask(prompt):
        return ambiente.ollama(prompt,photo).strip(' .\n')
    def choose(prompt,options):
        ans=ask(prompt+" Return one digit only. If uncertain return 0.")
        return options[int(ans)] if ans in [str(i) for i in range(len(options))] else options[0]
    cover=choose("Truck or debris container load: 0 cannot assess or no truck/container, 1 clearly uncovered loose load, 2 partially covered load, 3 tarp visible over load.",COVERS)
    progress(cover)
    material=choose("Which visible waste material? 0 unclear or hidden, 1 broken concrete or bricks, 2 wood, 3 metal, 4 plastic, 5 mixed debris, 6 other.",MATERIALS)
    plate=re.sub(r'[\s.-]','',ask("Read the vehicle license plate exactly. Return only the plate or NONE if unreadable.").upper())
    if not re.fullmatch(r'(?:[A-Z]{4}\d{2}|[A-Z]{2}\d{4})',plate):plate=''
    return cover,material,plate

def message(row):
    if row['state']=='Prueba':return 'Tarjeta sintética del ZIP. Solo verifica fecha y ubicación. Excluida como respaldo.'
    if row['state']=='Pendiente' and row['cover']==COVERS[0]:return 'Analizando la imagen en el equipo de la oficina…'
    if row['state']=='Sin IA':return 'No se pudo consultar el modelo. Revisa la carga en terreno.'
    if row['cover'] in COVERS[1:3]:return 'Posible dispersión. Si se trasladan escombros en sacos o contenedores, revisa y asegura la cubierta antes de partir. Ley de Tránsito, art. 192 ter.'
    if row['cover']==COVERS[0]:return 'Si es un traslado, no se distingue la cobertura. Toma otra foto lateral con la carga completa a la vista.'
    return 'Se aprecia una cubierta. Comprueba bordes, fijaciones y posibles aberturas en terreno. Una imagen no acredita el sellado.'

def material_visual(photo):
    caption=ambiente.ollama("Describe visible objects, materials and conditions in one short sentence. Do not infer hidden details.",photo,limit=65).lower()
    if re.search(r"\b(truck|lorry)\b",caption) and re.search(r"\b(rubble|demolition debris|construction debris)\b",caption) and not re.search(r"\b(no|not|without)\b",caption):
        return "Escombros"
    return MATERIALS[0]

def guia(row):
    if row["state"] in ("Pendiente","Prueba"):return message(row)
    if row["state"]=="Sin IA":return "No se obtuvo una evaluación visual. Solicita revisión en oficina."
    posible=row["material"]=="Escombros" and row["cover"]==COVERS[0]
    keys,_=rag.recuperar(dict(senal=row["signal"],cubierta=row["cover"],material=row["material"],nota=row["note"]+(" posible transporte" if posible else "")),True)
    if not keys:
        return "Sin norma identificable con esta evidencia. Añade una foto de contexto o pide revisión. Esto no acredita cumplimiento."
    prefijo="Posibles escombros. No se pudo verificar la cobertura. Confirma si habrá traslado.\n\n" if posible else ""
    return prefijo+"\n\n".join("Verificar "+n["nombre"]+"\n"+n["condicion"]+" "+n["riesgo"]+"\nQué hacer · "+n["medida"] for n in (rag.CATALOGO[k] for k in keys))

def install(app,db,inspect_photo,template,visual_types):
    with app.app_context():
        db().executescript("""
        CREATE TABLE IF NOT EXISTS fieldkeys(p INTEGER PRIMARY KEY,code TEXT UNIQUE);
        CREATE TABLE IF NOT EXISTS captures(fid INTEGER PRIMARY KEY,receipt TEXT UNIQUE,worker TEXT,uploaded TEXT,origin TEXT,state TEXT,cover TEXT,material TEXT,plate TEXT,correction TEXT DEFAULT '',hash TEXT);
        UPDATE captures SET state='Sin IA' WHERE state='Pendiente';
        """)
    def run(fid,photo,work,kind):
        hazard=False
        try:
            def progress(value):
                with app.app_context():
                    db().execute("UPDATE captures SET cover=? WHERE fid=? AND state='Pendiente'",(value,fid))
                    db().commit()
            if kind=="truck":cover,material,plate=visual(photo,progress)
            else:
                cover,material,plate=COVERS[0],MATERIALS[0],""
                signal=ambiente.visual_check(photo)
                if signal=="offline":raise ValueError()
                hazard=signal=="roof"
                if signal=="cover":cover=COVERS[1]
            state="Sugerencia IA"
        except Exception:
            cover,material,plate,state=COVERS[0],MATERIALS[0],"","Sin IA"
        if state=="Sugerencia IA" and material==MATERIALS[0] and not hazard and cover==COVERS[0]:
            try:material=material_visual(photo)
            except Exception:pass
        key,verified=equipo.classify(photo,visual_types)
        topics=equipo.classify_topics(photo) if state=="Sugerencia IA" else []
        with app.app_context():
            con=db()
            if not con.execute("SELECT 1 FROM fieldlog WHERE p=? AND fid=?",(work["id"],fid)).fetchone():return
            if cover in COVERS[1:3]:con.execute("UPDATE observations SET signal='cover' WHERE fid=?",(fid,))
            equipo.archive(con,fid,topics)
            equipo.finish(con,fid,work,template,key,verified,state,cover,material,hazard)
            con.execute("UPDATE captures SET state=?,cover=?,material=?,plate=? WHERE fid=? AND state='Pendiente'",(state,cover,material,plate,fid))
            con.commit()

    @app.post('/clave/<int:p>')
    def key(p):
        con=db()
        if not con.execute("SELECT 1 FROM projects WHERE id=? AND owner=?",(p,session['mail'])).fetchone():abort(404)
        con.execute("DELETE FROM fieldkeys WHERE p=?",(p,))
        if 'enable' in request.form:
            con.execute("INSERT INTO fieldkeys VALUES(?,?)",(p,secrets.token_hex(6).upper()))
        con.commit()
        return redirect(f"/equipo/{p}")

    @app.route('/terreno',methods=['GET','POST'])
    def field():
        con=db()
        f=request.form
        p=request.values.get("p")
        author=session.get("worker") or session.get("mail")
        if not author or not p:
            if request.method=='GET':return redirect('/movil')
            abort(403)
        if session.get("worker"):
            work=con.execute("SELECT projects.*,w.name AS person FROM projects JOIN members m ON projects.id=m.p JOIN workers w ON w.mail=m.mail WHERE projects.id=? AND m.mail=?",(p,author)).fetchone()
        else:work=con.execute("SELECT *,owner AS person FROM projects WHERE id=? AND owner=?",(p,author)).fetchone()
        if not work:abort(403)
        worker=work["person"]
        if request.method=='GET':
            rows=equipo.matrix_for(con,work,template)
            items=equipo.history(con,p,author)
            for item in items:item["guia"]=guia(item)
            return render_template('campo.html',work=work,items=items,options=equipo.photo_labels(rows))
        parent=f.get("parent") or None
        if parent and not con.execute("SELECT 1 FROM fieldlog WHERE p=? AND fid=? AND author=? AND closure='' AND parent IS NULL",(p,parent,author)).fetchone():abort(403)
        if parent and con.execute("""SELECT 1 FROM fieldlog l LEFT JOIN field_actions a ON a.fid=l.parent
                WHERE l.parent=? AND l.fid>coalesce(a.returned,0)""",(parent,)).fetchone():
            return {"error":"Ya hay una corrección en revisión. Espera la respuesta de oficina."},409
        file=request.files.get('photo')
        if not worker or not file:return {"error":"Indica nombre y foto."},400
        data=file.read()
        try:gps,taken,photo=inspect_photo(data,{})
        except Exception:return {"error":"Usa una fotografía legible JPG, PNG o WebP."},400
        now=datetime.now().astimezone()
        origin='EXIF' if gps else 'Sin ubicación'
        if not gps and f.get('lat') and f.get('lon'):
            try:
                lat,lon=float(f['lat']),float(f['lon'])
                if abs(lat)<=90 and abs(lon)<=180 and (lat or lon):
                    gps=f"{lat:.6f}, {lon:.6f}"
                    origin="Dispositivo al enviar, no GPS de captura"
            except ValueError:pass
        month=now.strftime('%Y-%m')
        try:
            moment=datetime.strptime(taken,"%Y:%m:%d %H:%M:%S")
            if moment<=now.replace(tzinfo=None):month=moment.strftime('%Y-%m')
        except ValueError:taken=""
        name=secure_filename(file.filename)
        if name.lower().endswith(".jfif"):name=name[:-5]+".jpg"
        if not name.lower().endswith(('.jpg','.jpeg','.png','.webp','.tif','.tiff','.bmp')):return {"error":"Selecciona JPG, PNG o WebP."},400
        test=digest(data) in TEST
        if parent and (test or con.execute("SELECT 1 FROM captures JOIN fieldlog USING(fid) WHERE (fid=? OR parent=?) AND hash=?",(parent,parent,digest(data))).fetchone()):
            return {"error":"Usa una nueva foto para mostrar la corrección."},400
        receipt=secrets.token_urlsafe(24)
        fid=con.execute("INSERT INTO files VALUES(NULL,?,?,?,?,?,?,?,?,0)",(work['id'],month,name,data,"","","" if origin!="EXIF" else gps,taken)).lastrowid
        con.execute("INSERT INTO observations(fid) VALUES(?)",(fid,))
        con.execute("INSERT INTO captures VALUES(?,?,?,?,?,?,?,?,?,?,?)",(fid,receipt,worker,now.isoformat(timespec='seconds'),origin+' '+gps,'Prueba' if test else 'Pendiente',COVERS[0],MATERIALS[0],'','',digest(data)))
        con.execute("INSERT INTO fieldlog(fid,p,author,parent,note) VALUES(?,?,?,?,?)",(fid,p,author,parent,f.get('note','')[:500]))
        if request.files.get("voice"):
            voice=request.files["voice"].read()
            if voice.startswith(bytes.fromhex("1a45dfa3")):
                con.execute("INSERT INTO voice_notes VALUES(?,?)",(fid,voice))
        con.commit()
        if not test:POOL.submit(run,fid,photo,dict(work),f.get('kind','other'))
        return {"receipt":receipt,"month":month,"work":work["name"],"fid":fid,"origin":(origin+" "+gps).strip()}

    @app.post('/ubicacion-terreno/<receipt>')
    def device_location(receipt):
        try:
            lat=float(request.form['lat'])
            lon=float(request.form['lon'])
            if not (-90<=lat<=90 and -180<=lon<=180 and (lat or lon)):raise ValueError()
        except (KeyError,ValueError):return {"error":"Coordenadas inválidas"},400
        con=db()
        author=session.get("worker") or session.get("mail")
        if not author:abort(403)
        origin=f"Dispositivo al enviar, no GPS de captura {lat:.6f}, {lon:.6f}"
        result=con.execute("""UPDATE captures SET origin=? WHERE receipt=? AND trim(origin)='Sin ubicación'
           AND fid IN (SELECT fid FROM fieldlog WHERE author=?)""",(origin,receipt,author))
        con.commit()
        if not result.rowcount:abort(409)
        return {"origin":origin}

    @app.get('/estado-terreno/<receipt>')
    def state(receipt):
        row=db().execute("SELECT state,cover,material,plate,uploaded,origin,taken,l.confidence,l.alert,l.fid,l.parent,l.note,o.signal FROM captures JOIN files ON files.id=captures.fid JOIN fieldlog l ON l.fid=captures.fid LEFT JOIN observations o ON o.fid=l.fid WHERE receipt=? AND l.author=?",(receipt,session.get("worker") or session.get("mail"))).fetchone()
        if not row:abort(404)
        result=dict(row)|dict(message=guia(row))
        entry=db().execute("SELECT topics FROM field_topics WHERE fid=?",(row["fid"],)).fetchone()
        if entry:
            tags=json.loads(entry[0])
            if isinstance(tags,list):
                result.update(confidence="Alta para la carpeta",carpetas=tags)
        return result

def context(con,p,files):
    code=con.execute("SELECT code FROM fieldkeys WHERE p=?",(p,)).fetchone()
    captures=[]
    for x in files:
        row=con.execute("SELECT * FROM captures WHERE fid=?",(x['id'],)).fetchone()
        if row:
            item=dict(row)
            item.update(message=message(row),taken=x["taken"],filename=x["filename"])
            x["capture"]=item
            captures.append(item)
    return code[0] if code else "",captures

def logs(captures):
    cols="fid filename worker uploaded taken origin state cover material plate correction message hash".split()
    return [["ID","Archivo","Operador","Recepción","Captura EXIF","Ubicación y fuente","Estado","Cubierta","Material","Patente","Corrección","Acción","SHA256"]]+[[row[k] for k in cols] for row in captures]

def monthly(refs,photos,work,m):
    out=[["Faena","Mes","RCA indicada","Fuente de ejemplo · Proyecto A","Control","Fotos propuestas","Observación","Pendiente"]]
    real=[c for c in photos if c["state"]!="Prueba"]
    for n in (16,17,18,26):
        row=refs[n]
        ids=", ".join("#"+str(c["fid"]) for c in real)
        if n==17:
            info=f"{sum(bool(c['plate']) for c in real)} fotos con patente informada. No equivale al número de viajes."
            todo="Contrastar registro de portería, horarios y guías."
        else:
            info=f"{sum(c['cover'] in COVERS[1:3] for c in real)} fotos con carga expuesta o parcial. {sum(c['cover']==COVERS[0] for c in real)} sin cobertura verificable."
            todo="Revisar protección y dispersión de material. Validar contra el compromiso real."
        out.append([work['name'],m,work['rca'],row['ref'],row['title'],ids,info if real else 'Sin evidencia de terreno',todo])
    return out

def sinader(work,month,moves,extra):
    from decimal import Decimal
    rows=[["Obra","Comuna","Período","Fecha despacho","Residuo","Código LER","Cantidad original","Unidad","Toneladas","Transportista","Patente","Destinatario","Tratamiento","Guía o referencia","Revisión pendiente"]]
    for v in moves:
        if v['stage']!='Despachado' or v['kind']=='Posible residuo peligroso':continue
        e=extra.get(v["id"],{})
        tons=e.get("weight","") if v["unit"]=="m³" else str(Decimal(str(v["qty"]))/(1000 if v["unit"]=="kg" else 1))
        values=[work["name"],work["place"],month,v["day"],v["kind"],e.get("ler",""),v["qty"],v["unit"],tons,v["carrier"],e.get("truck",""),v["dest"],e.get("treatment",""),v["note"]]
        gaps=[k for k,x in zip(rows[0],values) if not x]
        rows.append(values+[", ".join(gaps) or "Verificar clasificación, destinatario y pesaje"])
    return rows
