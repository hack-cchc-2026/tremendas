"""Informe mensual independiente de las vistas de EcoFaena."""
import io,re
from datetime import date
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,CondPageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
from plazos import schedule
from espacio import SCALES

regular,bold="Helvetica","Helvetica-Bold"
if Path("C:/Windows/Fonts/segoeui.ttf").exists():
    regular,bold="EcoText","EcoBold"
    for key,name in [(regular,"segoeui"),(bold,"segoeuib")]:
        pdfmetrics.registerFont(TTFont(key,"C:/Windows/Fonts/"+name+".ttf"))
navy="#16354B"
green="#146D54"

def generate(work,month,person,files,moves,totals,findings,summary,question,answers,questions,missing,plan,source,tasks,base,simulation=False,cards=()):
    sectorial=work["scale"]==SCALES[0]
    buf=io.BytesIO()
    title="Informe de seguimiento ambiental"
    pdf=SimpleDocTemplate(buf,pagesize=A4,leftMargin=48,rightMargin=48,topMargin=68,bottomMargin=64,title=title,author="EcoFaena")
    story=[]
    def text(value,size=10,color="#304759",strong=False,after=6,before=0,keep=False):
        content=escape(re.sub(r"[\x00-\x08\x0b-\x1f]"," ",str(value))).replace("\n","<br/>")
        style=ParagraphStyle("p",fontName=bold if strong else regular,fontSize=size,leading=size*1.4,spaceAfter=after,spaceBefore=before,textColor=HexColor(color),keepWithNext=keep)
        story.append(Paragraph(content,style))
    def section(value):
        story.append(CondPageBreak(110))
        text(value,15,green,True,8,13,True)
    def sub(value):
        story.append(CondPageBreak(68))
        text(value,11,navy,True,3,7,True)
    def page(c,d):
        c.saveState()
        c.setFont(bold,10)
        c.setFillColor(HexColor(green))
        c.drawString(54,803,"EcoFaena   /   GESTIÓN AMBIENTAL")
        c.setFont(regular,9)
        c.drawRightString(541,803,("SIMULACIÓN    ·    " if simulation else "")+"BORRADOR    /    "+month)
        c.setFillColor(HexColor(navy))
        c.drawString(54,34,"Seguimiento de obra    ·    "+str(date.today()))
        c.drawRightString(541,34,"Página "+str(d.page))
        c.restoreState()
    text(title,23,navy,True,2)
    text("Cumplimiento de RCA y antecedentes de la DIA" if not sectorial else "Normativa ambiental, permisos sectoriales y control de residuos",14,green,True,12)
    text(f"{work['name']}   ·   {work['place']}   ·   {month}",13,navy,True)
    if sectorial:text(f"Preparado para {person}. Seguimiento de permisos y registros ambientales.")
    else:text(f"Preparado para {person}. Referencia de la RCA: {work['rca'] or 'sin identificador registrado'}.")
    if simulation:text("Ejercicio con datos ficticios. Sin valor para declaraciones oficiales.",10,"#92451D",True)
    section("01   Resumen ejecutivo")
    confirmed=sum(bool(x["confirmed"]) for x in files)
    possible=sum(h["level"]=="Posible incumplimiento" for h in findings)
    text(f"Se registraron {len(files)} archivos y {len(moves)} movimientos. Se clasificaron {confirmed} archivos por revisión manual o automática. Hay {len(findings)} puntos por revisar, de los cuales {possible} se identificaron como posibles incumplimientos.")
    text("La revisión es preliminar. Una clasificación confirmada, un documento ausente o una alerta automática no constituyen por sí solos una certificación de cumplimiento ni una infracción acreditada.")
    if isinstance(summary,dict):
        sub("Prioridad seleccionada por la IA local · Qwen 2.5")
        text(summary["resumen"])
        text("Acción propuesta según el control priorizado: "+summary["accion"],10,green,True)
    else:
        text("Análisis de IA en proceso. Regenera el informe al finalizar." if summary=="pending" else "IA no disponible al emitir este informe. Se presentan las verificaciones por reglas.")
    if question:text("Pregunta de seguimiento de la IA: "+question)
    if cards:section("Diagnóstico por evidencia · IA local · Borrador")
    for card in cards:
        sub(card["title"])
        if card["state"]!="ready":
            text({"pending":"Análisis pendiente. Genera nuevamente el PDF al finalizar.","offline":"Modelo sin respuesta. Reintenta desde la obra."}.get(card["state"],card["state"]))
            continue
        for label,value in card["lines"].items():text(label+" · "+value)
        for norma in card.get("sources",[]):
            sub("Norma por verificar · "+norma["nombre"])
            text(norma["condicion"]+" "+norma["riesgo"])
            text(norma["url"],9,green)
        if not card.get("sources"):text("Sin norma estatal identificada con suficiente respaldo.")
        text(card["ref"],9,green)
    section("02   Hallazgos y medidas de mejora")
    if not findings:text("Sin alertas detectadas en los controles evaluados. Verificar la cobertura de antecedentes antes de cerrar el período.")
    for i,h in enumerate(findings,1):
        sub(f"{i}. {h['title']} · {h['level']}")
        text(h["why"])
        text("Medida recomendada: "+h["step"])
        if h["src"]:text("Referencia: "+h["src"],9,green)
    section("03   Plazos y responsables")
    if plan:
        schedule(plan)
        text(f"Fuente: {source}. Se incluyen todos los compromisos de la versión seleccionada, incluso los que se extienden fuera del mes.")
        text("Notificación: "+(plan.get("notice") or "sin registrar")+". Inicio de obra: "+(plan.get("start") or "sin registrar")+".")
        if plan.get("five"):text("Revisar inicio efectivo al quinto aniversario de la notificación: "+plan["five"]+". Referencia condicional: art. 25 ter de la Ley 19.300.")
        if plan.get("blank"):text("Páginas o bloques sin texto legible: "+", ".join(map(str,plan["blank"])))
        if not plan["rows"]:text("No se extrajeron cláusulas automáticamente. Revisar el documento original.")
        for r in sorted(plan["rows"],key=lambda x:x["end"] or "9999"):
            sub(f"{r['end'] or 'Fecha por definir'} · {r['topic']} · {r['state']}")
            text(f"Inicio de tarea: {r['begin'] or 'sin registrar'}. Frecuencia: {r['freq'] or 'por verificar'}. {r['basis']}. "+("Fecha superada sin cierre registrado." if r["late"] else ""))
            text(f"Fuente {r['source']} · {r['quote']}")
            text(f"Responsable: {r['person'] or 'por asignar'}. Respaldo: {r['proof']}. "+r["note"])
    elif sectorial:text("Contrastar las fechas de vigencia de los permisos y registros sectoriales con sus documentos originales.")
    else:text("Sin resolución cargada en RCA y plazos. No se han determinado vencimientos contractuales de la obra.")
    for t in tasks:text(f"Tarea · {t['title']} · {t['person']} · {t['due'] or 'sin fecha'} · {t['state']}")
    if answers.get("due"):text("Próxima revisión de terreno: "+answers["due"])
    for x in files:
        if x["meta"].get("vence"):text(f"Vencimiento documental · {x['meta']['vence']} · {x['filename']}")
    section("04   Verificación de terreno")
    if not answers:text("No consta inspección de terreno en este período.")
    for k,q in questions.items():
        if k in answers:text(q+"  "+answers[k])
    for key,label in dict(phase="Etapa",responsible="Responsable",start="Ingreso del lote",acute="Tóxicos agudos anuales en kg",other="Otros peligrosos anuales en toneladas",notes="Observaciones").items():
        if answers.get(key):text(label+" · "+answers[key])
    section("05   Residuos y trazabilidad")
    if not totals:text("No hay cantidades registradas. No se estiman volúmenes mediante fotografías.")
    for (kind,unit),g in totals.items():
        sub(kind+" · "+unit)
        text("  /  ".join(s+" "+str(g.get(s,"sin registro")) for s in ("Generado","Despachado","Recibido")))
    for v in moves:
        text(f"{v['day']} · {v['kind']} · {v['stage']} · {v['qty']} {v['unit']} · {v['carrier']} · {v['dest']} · {v['note']}"+(f" · Comprobante #{v['proof']}" if v["proof"] else ""))
    for v in base[1:]:text(f"SINADER preliminar · {v[3]} · LER {v[5] or 'pendiente'} · {v[8] or 'sin peso en'} t · Tratamiento: {v[12] or 'pendiente'}. Revisión: {v[-1]}.")
    section("06   Evidencias y análisis individual")
    if not files:text("No se adjuntaron evidencias en el período seleccionado.")
    for x in files:
        a=x["analysis"]
        sub(f"#{x['id']} · {x['filename']}")
        text(a["title"]+" · "+("Clasificación confirmada" if x["confirmed"] else "Pendiente de revisión"))
        if x["warning"]:text(x["warning"])
        if x.get("capture"):
            entry=x.get("field")
            if entry:
                if x["controls"]:text("Controles vinculados o propuestos: "+" / ".join(x["controls"]))
                text("Control de terreno · Confianza "+entry["confidence"]+" · "+entry["note"]+" · "+entry["resolution"])
                if entry["parent"]:text("Evidencia posterior a la foto #"+str(entry["parent"]))
                if entry["closure"]:text("Cierre en oficina · "+entry["closure"])
            c=x["capture"]
            text(f"{c['state']} · {c['worker']} · {c['origin']} · {c['cover']} · {c['material']} · {c['plate'] or 'Patente sin verificar'}. {c['message']} {c['correction']}")
        if x["gps"] or x["taken"]:text(f"Captura: {x['taken'] or 'sin fecha'} · GPS: {x['gps'] or 'sin ubicación'}")
        if a["found"]:text("Coincidencias: "+", ".join(a["found"]))
        if a["issues"]:text("Revisar: "+" ".join(a["issues"]))
        text(a["action"]+" Referencia: "+a["ref"])
        if x["reason"]:text("Justificación: "+x["reason"])
        if isinstance(x["opinion"],dict):text("IA · "+x["opinion"]["evidencia"]+" "+x["opinion"]["pregunta"])
    section("07   Respaldos por verificar")
    text("Lista orientativa de controles de la obra y permisos sectoriales. Validar aplicabilidad y frecuencia con los instrumentos originales.")
    for item,state in missing:text(state+" · "+item,9)
    if not missing:text("No quedan pendientes en la matriz seleccionada.")
    pdf.build(story,onFirstPage=page,onLaterPages=page)
    return buf.getvalue()
