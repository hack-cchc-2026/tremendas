import re,io,json,calendar
import espacio
from datetime import date,timedelta
from flask import request,session,abort,redirect,render_template,flash,send_file
from documentos import extract,normalize
from ambiente import csv_bytes
from werkzeug.utils import secure_filename

TOPICS=[
 ("Residuos","residu|escombr|respel|acopio|recicla|vertedero","Guías, registros y certificados de destino"),
 ("Ruido y vibraciones","ruido|acustic|vibraci","Medición, ubicación y registro del control"),
 ("Aire y polvo","emisi|polvo|particul|humecta","Bitácora de medidas y fotos fechadas"),
 ("Transporte","camion|transport|vehicul|carga","Guía, patente y registro de traslado"),
 ("Agua","agua|efluent|cauce|derrame","Resultados de monitoreo y bitácora"),
 ("Comunidad","vecin|comunidad|reclamo","Registro de comunicaciones"),
 ("Seguimiento","informe|reporte|monitore|superintendencia","Copia y acuse de recibo")]
def parse(name,data):
    rows=[]
    blank=[]
    pages=0
    seen=set()
    for page,chunk in enumerate(extract(name,data),1):
        pages=page
        if not chunk.strip():
            blank.append(page)
            continue
        for raw in re.split(r'(?<=[.;!?])\s+(?=[A-ZÁÉÍÓÚ0-9])|\n\s*[•●]\s*',chunk):
            original=" ".join(raw.split())
            t=normalize(original)
            if len(original)<15 or t in seen:continue
            if not re.search(r"\b(debera\w*|debe[n]?|se exige|se prohibe|se compromete|obligacion\w*|tendra que|mantendra|implementara|presentara|realizara|remitira|reportara|efectuara|enviara|entregara|previo al|antes de|cada mes|mensualmente|diariamente|semanalmente|plazo de|no podra|se aplicara|se realizara|se mantendra|cumplira)\b",t):continue
            seen.add(t)
            topic,_,proof=next((item for item in TOPICS if re.search(item[1],t)),("Otros compromisos","","Documento o acta de verificación"))
            phase=next((x for x in ["construcción","operación","cierre","excavación","demolición"] if normalize(x) in t),"Por precisar")
            freq=next((x for x in ["diaria","semanal","mensual","trimestral","semestral","anual"] if x in t),"")
            rows.append(dict(source=page,quote=original,topic=topic,proof=proof,phase=phase,freq=freq,person="",due="",begin="",state="Por revisar",note=""))
    return dict(rows=rows,pages=pages,blank=blank)

def timing(row,start,notice):
    t=normalize(row["quote"])
    if row["due"]:return row["due"],"Fecha ingresada por el usuario"
    if re.search(r"\b(habil|habiles)\b",t):return "","Días hábiles · verificar calendario y hecho inicial"
    iso=re.search(r"(?:hasta el|a mas tardar el|antes del|vence el)\s+(\d{1,2})[ /.-]+(\d{1,2})[ /.-]+(\d{4})",t)
    if iso and " antes del " not in t:
        try:return str(date(*map(int,iso.groups()[::-1]))),"Fecha explícita · verificar"
        except ValueError:pass
    relative=re.search(r"\b(\d+)\s+dias?\s+corridos?\s+(?:contados?\s+)?(antes de[l]?|despues de[l]?|desde el|desde la|siguientes al|posteriores al)\s+(inicio de (?:la )?(?:obra|construccion)|notificacion)",t)
    if relative:
        n,relation,event=relative.groups()
        anchor=notice if event=="notificacion" else start
        if anchor and int(n)<36500:
            return str(date.fromisoformat(anchor)+timedelta(days=int(n)*(-1 if relation.startswith("antes") else 1))),"Estimación desde "+event+" · verificar cómputo"
        return "","Falta confirmar fecha de "+event
    return "",row["freq"] or "Definir fecha según el hito y la cláusula"

def schedule(doc):
    dates=[]
    for r in doc["rows"]:
        r["end"],r["basis"]=timing(r,doc["start"],doc["notice"])
        if r["end"]:
            end=date.fromisoformat(r["end"])
            begin=min(end,date.fromisoformat(r["begin"])) if r["begin"] else end
            dates.extend([begin,end])
            r["late"]=end<date.today() and r["state"] not in ("Verificado","No aplica")
        else:r["late"]=False
    if dates:
        first,last=min(dates),max(dates)
        span=(last-first).days+1
        for r in doc["rows"]:
            if r["end"]:
                end=date.fromisoformat(r["end"])
                begin=min(end,date.fromisoformat(r["begin"])) if r["begin"] else end
                r["left"]=round(96*(begin-first).days/span,3)
                r["width"]=round(96*((end-begin).days+1)/span,3)
        doc.update(first=str(first),last=str(last))
    if doc["notice"]:
        d=date.fromisoformat(doc["notice"])
        doc["five"]=str(d.replace(year=d.year+5,day=min(d.day,calendar.monthrange(d.year+5,d.month)[1])))
    return doc

def install(app,db):
    with app.app_context():
        db().execute("CREATE TABLE IF NOT EXISTS rca_docs(id INTEGER PRIMARY KEY,p INTEGER,name TEXT,data BLOB,doc TEXT)")
    @app.route('/rca/<int:p>',methods=['GET','POST'])
    def rca_plan(p):
        con=db()
        work=con.execute("SELECT * FROM projects WHERE owner=? AND id=?",(session["mail"],p)).fetchone()
        if not work:abort(404)
        if work["scale"]==espacio.SCALES[0]:
            if request.method=="POST":abort(400)
            return redirect(f"/obra/{p}#normativa")
        versions=con.execute("SELECT id,name FROM rca_docs WHERE p=? ORDER BY id DESC",(p,)).fetchall()
        idx=request.args.get("v",versions[0]["id"] if versions else 0)
        record=con.execute("SELECT id,name,doc FROM rca_docs WHERE p=? AND id=?",(p,idx)).fetchone()
        doc=json.loads(record["doc"]) if record else None
        f=request.form
        if request.method=="POST":
            action=f["action"]
            if action=="upload":
                file=request.files["rca"]
                data=file.read()
                name=secure_filename(file.filename)
                try:
                    if not name.lower().endswith((".pdf",".docx",".txt")):raise ValueError()
                    result=parse(name,data)
                    if result["pages"]==len(result["blank"]):raise ValueError()
                except Exception:
                    flash("No hay texto legible. Usa PDF con texto, DOCX o TXT. Aplica OCR antes si es un escaneo.")
                    return redirect(request.path)
                result.update(start="",notice="")
                idx=con.execute("INSERT INTO rca_docs(p,name,data,doc) VALUES(?,?,?,?)",(p,name,data,json.dumps(result))).lastrowid
            elif doc:
                if action=="anchors":
                    for key in ("start","notice"):
                        if f[key]:date.fromisoformat(f[key])
                        doc[key]=f[key]
                elif action=="add":
                    doc["rows"].append(dict(source="Manual",quote=f["text"][:3000],topic="Control añadido",proof="Verificar respaldo",phase="",freq="",person="",due="",begin="",state="Por revisar",note=""))
                elif action=="edit":
                    r=doc["rows"][int(f["index"])]
                    for key in ("person","due","begin","state","note","proof"):
                        r[key]=f[key][:500]
                    if r["begin"] and r["due"] and r["begin"]>r["due"]:
                        flash("El inicio debe ser anterior o igual a la fecha límite.")
                        return redirect(request.url)
                    if r["state"] in ("Verificado","No aplica") and not r["note"].strip():
                        flash("Indica el respaldo o motivo antes de cerrar un control.")
                        return redirect(request.url)
                con.execute("UPDATE rca_docs SET doc=? WHERE id=? AND p=?",(json.dumps(doc),idx,p))
            con.commit()
            return redirect(request.path+"?v="+str(idx)+"&m="+(request.args.get("m") or str(date.today())[:7]))
        if doc:
            schedule(doc)
            if "original" in request.args:
                return send_file(io.BytesIO(con.execute("SELECT data FROM rca_docs WHERE id=? AND p=?",(idx,p)).fetchone()[0]),download_name=record["name"],as_attachment=True)
            if "csv" in request.args:
                keys="source topic quote phase freq begin end basis person proof state note".split()
                rows=[["Página o bloque","Tema","Cláusula","Fase","Frecuencia","Inicio","Vencimiento","Origen fecha","Responsable","Evidencia sugerida","Estado","Comentario"]]+[[r[k] for k in keys] for r in doc["rows"]]
                return send_file(io.BytesIO(csv_bytes(rows)),download_name="Seguimiento_RCA.csv",as_attachment=True)
        return render_template("plazos.html",doc=doc,record=record,versions=versions,work=work,reportmonth=str(date.today())[:7])
