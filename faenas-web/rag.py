"""Recuperación léxica local. Síntesis revisadas, no citas textuales ni dictámenes."""
import re
from documentos import normalize

def fuente(nombre, numero, condicion, riesgo, medida, cierre):
    return dict(nombre=nombre,url="https://www.bcn.cl/leychile/navegar?idNorma="+numero,
                condicion=condicion,riesgo=riesgo,medida=medida,cierre=cierre)

CATALOGO={
 "escombros":fuente("Ley de Tránsito · art. 192 ter · PDF p. 101","1007469",
 "Confirma con la guía que se retiran o transportan escombros en sacos o contenedores.",
 "Una cobertura incompleta podría permitir caída de material o dispersión de polvo.",
 "Antes del traslado, cubrir y asegurar la carga para impedir caídas y dispersión.",
 "Registrar la carga completa ya cubierta y adjuntar la guía que identifica el material."),
 "polvo":fuente("DS 75/1987 de Transportes · art. 2","76048",
 "Verifica si el trayecto es urbano y si el material genera polvo.",
 "En esas condiciones una abertura puede permitir que el polvo se disperse al aire.",
 "Cubrir completamente con lona, plástico u otro sistema eficaz antes del traslado y revisar los bordes.",
 "Adjuntar foto lateral y posterior de la cubierta, identificación del material y ruta."),
 "bodega":fuente("DS 148 de Salud · art. 33 letra c) · PDF p. 13","226458",
 "Confirma que se almacenan residuos peligrosos y comprueba si existe un diseño excepcional autorizado.",
 "Un almacenamiento sin techo o protección podría exponer los residuos a humedad, temperatura y radiación.",
 "Pedir al encargado que verifique la autorización del sitio y restablezca la protección exigida antes de continuar el acopio.",
 "Adjuntar identificación del residuo, autorización y foto panorámica del sitio protegido."),
 "gestor":fuente("Ley 20.920 · art. 5 · PDF p. 4","1090894",
 "Verifica el tipo de residuo, el destinatario y si procede manejo propio conforme a la ley o un régimen especial.",
 "La falta de respaldo impide verificar la entrega a un gestor autorizado. No demuestra una entrega irregular.",
 "Comprobar que la autorización del gestor cubre el tratamiento del residuo antes de entregarlo.",
 "Contrastar autorización, guía y comprobante de recepción del mismo despacho.")
}

def recuperar(datos, foto):
    visual=normalize(datos.get("descripcion visual tentativa",""))
    contexto=normalize(" ".join(str(datos.get(k) or "") for k in ("extracto","nota","material","revision","controles")))
    texto=visual+" "+contexto
    signal=datos.get("senal")
    camion=bool(re.search(r"camion|truck|lorry|tolva|traslado|transporte|retiro",texto))
    restos=bool(re.search(r"escombro|rubble|debris",texto))
    carga=signal=="cover" or datos.get("cubierta") in ("Carga expuesta","Cubierta parcial")
    reglas=[]
    if carga or (camion and (restos or re.search(r"\b(polvo|cemento|arena|sand|dust|gravel)\b",texto))):
        if restos or carga:reglas.append("escombros")
        reglas.append("polvo")
    if signal=="roof" or re.search("tambores|barrels|drums|respel|residuos peligrosos",texto):
        reglas.append("bodega")
    if re.search("gestor|destinatario|disposicion final|recepcion de residuos",contexto):
        reglas.append("gestor")
    if foto and not reglas and camion:
        return [],"Se distingue un posible camión. La fotografía no acredita que lleve residuos ni que el material produzca polvo."
    if foto and not reglas:
        return [],"La imagen no permite identificar un incumplimiento de los controles disponibles."
    if foto:
        if "bodega" in reglas and signal=="roof":
            return reglas,"Posibles recipientes a la intemperie. La imagen no confirma su contenido ni el uso del sitio."
        if carga:
            return reglas,"Indicio de carga expuesta o parcialmente cubierta. Verifica el material y si se realizará un traslado."
        return reglas,"Condición por verificar. La imagen por sí sola no acredita la aplicabilidad de la norma."
    return reglas,""

def buscar_rca(datos,rows,terms):
    if datos.get("solo RCA"):return rows[:1]
    consulta=" ".join(str(datos.get(k) or "") for k in ("extracto","nota","revision","material","descripcion visual tentativa"))
    for patron,conceptos in [(r"truck|lorry","camiones transporte"),("debris|rubble","escombros residuos"),("drums|barrels","tambores almacenamiento"),("dust","polvo")]:
        if re.search(patron,consulta,re.I):consulta+=" "+conceptos
    palabras=terms(consulta)
    candidatos=[]
    for r in rows:
        comunes=palabras & terms(r["quote"])
        if len(comunes)>=2:candidatos.append((len(comunes),r))
    return [r for _,r in sorted(candidatos,key=lambda x:-x[0])[:2]]
