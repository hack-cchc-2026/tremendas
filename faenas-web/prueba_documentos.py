from io import BytesIO
from zipfile import ZipFile
from openpyxl import Workbook
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject, DictionaryObject
from documentos import analyze, compare

def check(name,data,key,expected):
    result=compare(analyze(name,data),key)
    assert result["state"].startswith(expected),result

buf=BytesIO()
book=Workbook()
book.active.append(["FECHA","Entrada","Salidas","RESPEL"])
book.save(buf)
check("planilla.xlsx",buf.getvalue(),"10-3","Coincidencia textual")
check("planilla.xlsx",buf.getvalue(),"12-3","Coincidencia parcial")
buf=BytesIO()
with ZipFile(buf,"w") as z:
    z.writestr("word/document.xml","<document><p><t>Permiso de edificación</t></p><p><t>Municipalidad Folio 12</t></p></document>")
check("archivo.docx",buf.getvalue(),"0-0","Coincidencia textual")
buf=BytesIO()
pdf=PdfWriter()
page=pdf.add_blank_page(width=500,height=500)
font=DictionaryObject({NameObject("/Type"):NameObject("/Font"),NameObject("/Subtype"):NameObject("/Type1"),NameObject("/BaseFont"):NameObject("/Helvetica")})
page["/Resources"][NameObject("/Font")]=DictionaryObject({NameObject("/F1"):font})
stream=DecodedStreamObject()
stream.set_data(b"BT /F1 12 Tf 20 400 Td (Certificado de disposicion final de residuos) Tj ET")
page[NameObject("/Contents")]=stream
pdf.write(buf)
check("archivo.pdf",buf.getvalue(),"10-2","Coincidencia textual")
check("permiso municipal.pdf",buf.getvalue(),"0-1","Sin coincidencia")
check("archivo.csv",b"Solicitud de permiso de edificacion DOM","0-0","Revisar")
check("archivo.csv",b"Comprobante de residuos recepcion pendiente","Comprobante de recepción","Revisar")
check("foto.jpg",b"","0-0","Sin texto")
check("archivo.csv",b"Borrador de comprobante de recepcion de residuos","Comprobante de recepción","Posible plantilla")
check("archivo.csv",b"Comprobante "+b"palabra "*200+b"recepcion residuos","Comprobante de recepción","Las palabras")
check("archivo.csv",b"Certificado de disposicion final de residuos no peligrosos","10-2","El certificado")
from documentos import metadata,inconsistencies
from ambiente import inspect
fields=metadata("Obra: Prueba\nVence: 01/04/2025\nCantidad: 12 m³")
assert fields["cantidad"]=="12 m³" and len(inconsistencies(fields,"Otra","2025-06"))==2
def alerts(**kwargs):
    return inspect({},"2025-02",[],{},kwargs)
assert not alerts(acute="12",other="12",plan="No")
assert len(alerts(acute="12.01",plan="No"))==1
assert not alerts(start="2024-08-31")
assert alerts(start="2024-08-27",extension="No")[0]["level"]=="Posible incumplimiento"
assert alerts(roof="No",exception="Sí")[0]["level"]=="Verificar excepción"
print("Pruebas documentales y ambientales correctas")
