"""Ilustraciones y resultados de ejemplo exclusivos de la demo aislada."""
import io,json,hashlib
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import pypdfium2

def scene(after):
    buf=io.BytesIO()
    c=Canvas(buf,pagesize=(510,264))
    def rect(x,y,w,h,color):
        c.setFillColor(HexColor(color))
        c.rect(x,y,w,h,fill=1,stroke=0)
    def polygon(coords,color):
        c.setFillColor(HexColor(color))
        path=c.beginPath()
        path.moveTo(*coords[0])
        for point in coords[1:]:path.lineTo(*point)
        path.close()
        c.drawPath(path,fill=1,stroke=0)
    rect(0,0,510,264,'#dfedf0')
    for x,h in [(0,85),(70,120),(210,76),(320,98),(400,136),(470,66)]:
        rect(x,57,65,h,'#b9d2d3')
        for k in range(3):
            rect(x+8+19*k,64,11,h-16,'#d3e4e3')
    rect(0,0,510,60,'#798f98')
    rect(46,55,414,23,'#132f48')
    polygon([(54,77),(54,122),(86,162),(158,162),(158,77)],'#f1ae3b')
    polygon([(67,121),(93,151),(132,151),(132,121)],'#193c52')
    rect(65,89,25,9,'#fff7c8')
    rect(143,77,6,84,'#b97921')
    polygon([(165,85),(165,143),(460,143),(438,85)],'#ce772b')
    for x in range(179,435,42):rect(x,90,7,46,'#f8ab44')
    polygon([(171,142),(200,162),(223,152),(255,176),(290,154),(329,164),(374,151),(393,165),(455,142)],'#726b62')
    if after:
        polygon([(158,136),(169,158),(251,182),(399,174),(464,150),(461,131)],'#13765c')
        for x in (180,270,360,440):
            c.setStrokeColor(HexColor('#143953'));c.setLineWidth(3);c.line(x,145,x-10,85)
    for x in (110,320,390):
        for r,color in [(31,'#102c41'),(16,'#c3d8d9'),(7,'#526d7c')]:
            c.setFillColor(HexColor(color));c.circle(x,54,r,fill=1,stroke=0)
    rect(0,217,510,47,'#173853')
    c.setFont('Helvetica-Bold',15);c.setFillColorRGB(1,1,1)
    c.drawString(17,235,'DESPUÉS / Cubierta visible' if after else 'ANTES / Carga expuesta')
    c.setFont('Helvetica',11);c.drawRightString(492,235,'SIMULACIÓN ILUSTRADA')
    c.save()
    out=io.BytesIO()
    pypdfium2.PdfDocument(buf.getvalue())[0].render(scale=1.5).to_pil().save(out,'PNG')
    return out.getvalue()

def seed(db):
    parent=None
    for after in (False,True):
        raw=scene(after)
        links=['16-1','18-2','26-0'] if after else []
        stamp='2026-12-18 10:'+('25' if after else '15')
        fid=db.execute("INSERT INTO files VALUES(NULL,2,'2026-12',?,?,?,'',?,?,?)",('despues.png' if after else 'antes.png',raw,'16-1' if after else '', '-33.450, -70.650',stamp.replace('-',':')+':00',int(after))).lastrowid
        db.execute("INSERT INTO observations(fid) VALUES(?)",(fid,))
        db.execute("INSERT INTO captures VALUES(?,?,?,?,?,?,?,?,?,?,?)",(fid,None,'Carlos Soto',stamp,'GPS simulado','Simulación','Cubierta visible' if after else 'Carga expuesta','Escombros','SIM-001','',hashlib.sha256(raw).hexdigest()))
        db.execute("INSERT INTO fieldlog(fid,p,author,parent,note,confidence,reason,proposed,alert,links,folder) VALUES(?,2,?,?,?,?,?,?,?,?,?)",
            (fid,'operador@example.invalid',parent,'Simulación · Se colocó la carpa' if after else 'Simulación · Sin cubierta al cargar','Alta' if after else 'Media','Clasificación simulada para probar el flujo. Sin evaluación real del modelo.',json.dumps(links or ['16-1']),int(not after),json.dumps(links),'16-1'))
        parent=fid
