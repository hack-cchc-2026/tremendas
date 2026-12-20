"""Comparación local de texto. Cada grupo exige una de sus alternativas."""
import io
import re
import unicodedata
import zipfile
from datetime import date,datetime
from xml.etree import ElementTree
from pathlib import Path

from openpyxl import load_workbook
from pypdf import PdfReader

SAN = "autorización sanitaria|resolución sanitaria|seremi de salud|secretaría regional ministerial de salud"
ACTO = "autoriza|autorízase|resuelve|resolución|otorga|autorización sanitaria"
TRANS = "transporte|transportista|transportistas|transportar|traslado"
DEST = "disposición final|relleno sanitario|vertedero|planta de tratamiento|sitio de recepción|instalación de destino"
CAP = "capacitación|capacitaciones|inducción|charla|entrenamiento"
REG = "registro|planilla|bitácora|fecha|control"
PEL = "respel|residuos peligrosos|residuo peligroso"
SUS = "suspel|sustancias peligrosas|sustancia peligrosa"
ENT = "entrada|entradas|ingreso|ingresos"
SAL = "salida|salidas|egreso|egresos|retiro|retiros"
MAT = "residuos|residuo|escombros|rcd|respel|material|desechos"
RULES = {
    "0-0": ("permiso de edificación|permiso de construcción", "dirección de obras|dom|municipalidad|director de obras"),
    "0-1": ("permiso municipal|patente municipal|autorización municipal|permiso de ocupación", "municipalidad|alcaldía|decreto alcaldicio|municipio"),
    "0-2": (SAN, ACTO, "resolución|seremi|servicio de salud|autoridad sanitaria"),
    "0-3": (SAN, "actualización|renovación|modificación|modifica|renueva|prórroga|rectifica"),
    "0-4": ("retc|sinader|sidrep|ventanilla única|registro de emisiones y transferencias de contaminantes", "declaración|declarado|declarados|declaración jurada|declaraciones"),
    "Autorización del transportista": (SAN, ACTO, TRANS, MAT),
    "Autorización del destino": (SAN, ACTO, DEST),
    "Comprobante de recepción": ("comprobante|certificado|ticket|boleta|constancia|guía|acta", "recepción|recibido|recibidos|recibió|recepcionado|recepcionados", MAT),
    "17-1": ("revisión técnica|revisiones técnicas", "gases|emisiones", "camión|camiones|patente|placa"),
    "17-3": (CAP, "personal|trabajadores|asistencia|participantes|asistentes"),
    "17-6": ("carga", "descarga", "programación|planificación|horario|fecha"),
    "18-0": (CAP, "ambiental|ambientales|medio ambiente"),
    "18-5": (CAP, "alerta|preemergencia|pre emergencia|emergencia", "mitigación|ambiental"),
    "18-6": ("supresor de polvo|control de polvo|supresor de material particulado", "aplicación|aplicado|aplicaciones|riego"),
    "37-1": (CAP, "plan de emergencia|plan de emergencias|plan de contingencia"),
    "39-0": (CAP, PEL, SUS, "manejo|almacenamiento|manipulación"),
    "40-1": (CAP, "epp|elementos de protección personal|equipos de protección personal"),
    "43-0": (REG, "profundidad|profundidades", "excavación|excavaciones"),
}
for n in (10,11,12):
    RULES[f"{n}-1"] = (SAN, ACTO, TRANS, DEST)
    RULES[f"{n}-2"] = ("certificado|certifica|certificamos|constancia", "disposición final|eliminación final", MAT)
for key in ("10-3","40-0","12-3"):
    RULES[key] = (ENT, SAL, SUS if key=="12-3" else PEL)
for key in ("27-0","28-0"):
    RULES[key] = ("carta|comunicado|circular|señores|estimados", "transportistas|transportista|conductores|empresa de transporte")

def extract(name, data):
    ext = Path(name).suffix.lower()
    stream = io.BytesIO(data)
    if ext == ".pdf":
        pdf = PdfReader(stream)
        for page in pdf.pages:
            yield page.extract_text() or ""
    elif ext in (".csv",".txt",".tsv",".md",".json",".xml"):
        try:
            yield data.decode("utf-8-sig")
        except UnicodeDecodeError:
            yield data.decode("cp1252")
    elif ext in (".docx", ".xlsx",".pptx",".odt",".ods",".odp"):
        with zipfile.ZipFile(stream) as z:
            if sum(i.file_size for i in z.infolist()) > 64000000:
                raise ValueError()
            if ext != ".xlsx":
                members=["word/document.xml"] if ext==".docx" else ["content.xml"]
                if ext==".pptx":members=[n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml",n)]
                for member in members:
                    xml=z.read(member)
                    if b"<!DOCTYPE" in xml:raise ValueError()
                    for p in ElementTree.fromstring(xml).iterfind(".//{*}p"):
                        yield "".join(p.itertext())
                return
        book = load_workbook(stream,read_only=True,data_only=True)
        try:
            for sheet in book:
                if sheet.sheet_state == "visible":
                    for row in sheet.values:
                        yield " ".join(str(v) for v in row if v is not None)
        finally:
            book.close()

def normalize(text):
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " " + re.sub("[^a-z0-9]+"," ",text).strip() + " "

def metadata(raw):
    fields={}
    for key,label in {"obra":"obra|proyecto|faena","emisor":"emisor|emitido por","dest":"destino|sitio de destino","carrier":"transportista","folio":"folio|resolución|certificado"}.items():
        match=re.search(r"(?im)^\s*(?:"+label+r")\s*(?:[:;]|n[°º])\s*([^\n;|]{1,100})",raw)
        if match:fields[key]=match[1].strip()
    for key,label in (("vence","vigente hasta|vencimiento|vence|válido hasta"),("fecha","fecha de emisión|fecha|emitido el")):
        match=re.search(r"(?i)\b(?:"+label+r")\s*[:;]?\s*(\d{1,4}[-/]\d\d?[-/]\d{1,4})",raw)
        if match:
            for fmt in ("%Y-%m-%d","%d-%m-%Y"):
                try:
                    fields[key]=datetime.strptime(match[1].replace("/","-"),fmt).date().isoformat()
                    break
                except ValueError:pass
    qty=re.search(r"(?i)\b(?:cantidad|volumen|peso neto)\s*[:;]?\s*(\d+(?:[.,]\d+)?\s*(?:kg|m3|m³|t|toneladas))\b",raw)
    if qty:fields["cantidad"]=qty[1]
    return fields

def inconsistencies(fields,work,m):
    issues=[]
    if fields.get("obra") and normalize(fields["obra"])!=normalize(work):
        issues.append("El nombre de obra del archivo no coincide con la faena.")
    for k in ("fecha","vence"):
        if fields.get(k):
            try:date.fromisoformat(fields[k])
            except ValueError:return issues+["Fecha ilegible."]
    if fields.get("vence") and fields["vence"][:7]<m:issues.append("El vencimiento es anterior al mes seleccionado.")
    if fields.get("fecha") and fields["fecha"][:7]>m:issues.append("Emisión posterior al mes seleccionado.")
    if fields.get("fecha") and fields.get("vence") and fields["fecha"]>fields["vence"]:issues.append("El vencimiento precede a la emisión.")
    return issues

def analyze(name,data):
    chunks=[]
    length=0
    try:
        for i,part in enumerate(extract(name,data)):
            length+=len(part)
            if length>1500000 or i>50000:
                return {"warning":"Archivo demasiado extenso para revisar automáticamente."}
            chunks.append(part)
    except Exception:
        return {"warning":"No se pudo extraer el texto. Revisa el formato o la protección del archivo."}
    text=normalize(" ".join(chunks))
    if not re.search("[a-z]{3}",text):
        return {"warning":"Sin texto legible. Si es una foto o un escaneo, revisa el original."}
    matches={}
    for group in set(g for groups in RULES.values() for g in groups):
        matches[group]=next((t for t in group.split("|") if normalize(t) in text),None)
    result={"_fields":metadata("\n".join(chunks)),"_version":3,"_excerpt":" ".join(chunks)[:2000]}
    windows=[text[i:i+750] for i in range(0,len(text),375)]
    generic=re.search(r" (ejemplo|modelo de solicitud|borrador|requisitos para|lista de documentos|matriz de cumplimiento|documentos requeridos|sin validez|anulado|anulada) ",text)
    restrictive=re.search(r" (solicitud|denegada|rechazada|revocada|no se autoriza|no autoriza|sin autorizacion) ",text)
    for key,groups in RULES.items():
        found=list(dict.fromkeys(matches[g] for g in groups if matches[g]))
        missing=[g.split("|")[0] for g in groups if not matches[g]]
        state="Coincidencia textual" if not missing else ("Coincidencia parcial" if found else "Sin coincidencia")
        if found and key.startswith(("0-","Autorización","10-1","11-1","12-1")) and restrictive:
            state="Revisar solicitud, rechazo o restricción"
        if key=="Comprobante de recepción" and re.search(r" (no recibido|no recibidos|sin recepcion|recepcion pendiente|pendiente de recepcion|recepcion rechazada) ",text):
            state="Revisar recepción pendiente o rechazada"
        if not missing and state=="Coincidencia textual":
            if generic:
                state="Posible plantilla, lista de requisitos o documento sin validez"
            elif not any(all(any(normalize(t) in section for t in group.split("|")) for group in groups) for section in windows):
                state="Las palabras aparecen en secciones separadas"
            elif key in ("10-2","11-2","12-2") and not re.search(r" (certifico|certificamos|certifica|certificado de disposicion final|certificado de eliminacion final) ",text):
                state="Verificar que sea un certificado de disposición"
            elif key=="10-2" and " residuos no peligrosos " in text:
                state="El certificado menciona residuos no peligrosos"
            elif key=="11-2" and (" respel " in text or " residuos peligrosos " in text):
                state="El certificado menciona residuos peligrosos"
            elif key.startswith(("0-","Autorización")) and not re.search(r" (folio|resuelve|otorga|autorizase|numero|n \d+|fecha|codigo|comprobante|certificado) ",text):
                state="Confirmar emisión y folio del documento"
        result[key]=dict(state=state,found=found,missing=missing)
    return result

def compare(report,key):
    return report.get(key,dict(state=report.get("warning","Sin regla específica. Revisar manualmente."),found=[],missing=[]))

def suggest(report,labels):
    candidates=[k for k in labels if k in RULES and compare(report,k)["state"]=="Coincidencia textual"]
    return candidates[0] if len(candidates)==1 else ""
