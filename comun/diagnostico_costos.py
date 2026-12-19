"""Diagnóstico de costos: plantilla Markdown estable y cifras verificables.
La clasificación local es una regla orientativa, no un predictor estadístico.
"""
from comun.costos import indicadores, clp, porcentaje, monto, efecto

AREAS = ("Cubicación y APU", "Materiales e insumos", "Mano de obra y rendimientos",
         "Maquinaria y subcontratos", "Gastos generales y contingencias", "Margen y flujo de caja")
CLAVES = ("cubicacion", "materiales", "mano_obra", "maquinaria", "generales", "margen")
NIVELES = ("BAJO", "MEDIO", "ALTO", "CRÍTICO")
FALTA = "[SUPUESTO] Sin evidencia específica"
SOLUCIONES = (
    "Contrastar cubicaciones, APU y planos aprobados; revisar partidas de mayor incidencia.",
    "Cotizar hormigón y acero, comparar ofertas equivalentes y controlar mermas/acopio.",
    "Medir rendimientos, dotación y reprocesos; coordinar cuadrillas con Prevención.",
    "Comparar utilización, tarifas, proveedores alternativos y condiciones de subcontratos.",
    "Contrastar Gantt, gastos por día, holguras, contingencias y exposición a reajustes.",
    "Actualizar flujo proyectado, cobros y costos pendientes; revisar margen contractual."
)


def contexto(etapa, presupuesto, gasto, escenario=None, ingreso=None, informe="", obra=""):
    r=indicadores(presupuesto,gasto)
    if ingreso is not None:
        monto(ingreso)
    if escenario and (escenario.get("presupuesto"),escenario.get("gasto"))!=(presupuesto,gasto):
        escenario=None
    return dict(etapa=etapa, **r, escenario=escenario, ingreso=ingreso,
                informe=informe[:6500], contexto=obra[:1800])


def riesgo_local(d):
    e=d["escenario"]
    pct=e["pct_base"] if e else d["sobrecosto_pct"]
    if pct is None:
        return "MEDIO", "[SUPUESTO] Presupuesto desconocido: revisión preventiva, no riesgo medido."
    if pct>=20: nivel="CRÍTICO"
    elif pct>=10: nivel="ALTO"
    elif pct>0 or not e: nivel="MEDIO"
    else: nivel="BAJO"
    if e:
        problema=f"El costo final sin medida se estima en {clp(e['sin_medida'])}; el resultado depende del gasto pendiente reportado. Revisar los supuestos antes de comprometer recursos."
    elif d["exceso"]:
        problema="El gasto acumulado supera el presupuesto. Falta estimar el costo pendiente para pronosticar el costo final."
    else:
        problema="[SUPUESTO] Sin costo pendiente ni avance físico no se puede descartar un desvío futuro; validar productividad y compromisos."
    return nivel,problema


def diagnostico_local(d):
    nivel,problema=riesgo_local(d)
    return dict(nivel=nivel, problema=problema,
        areas={k:dict(puntaje=2,riesgo=FALTA,solucion=s) for k,s in zip(CLAVES,SOLUCIONES)},
        alta="Costos y Planificación: validar cubicaciones, APU y gasto pendiente. Ahorro: por cuantificar.",
        media="Compras y obra: comparar cotizaciones equivalentes, controlar rendimientos y mermas. Ahorro: por cuantificar.",
        baja="Dirección: revisar contratos, contingencias y flujo de caja sin reducir calidad o seguridad. Ahorro: por cuantificar.",
        metodologia="Regla local: sobrecosto proyectado si existe; si no, acumulado. Texto libre no interpretado sin IA. Umbrales orientativos 0/10/20%. 80/20 pendiente de desglose. Puntaje 2 preventivo sin datos, no confirmado.",
        faltantes="APU, cubicaciones, desglose por partida, cotizaciones vigentes, avance físico, Gantt/holguras, proveedores, moneda, base IVA/tributaria, ingreso de venta y costo pendiente.")


def limpio(valor, limite=160):
    # Cada contenido dinámico permanece en una sola línea Markdown.
    s=" ".join(str(valor).split()).replace("|","/").replace("<","‹").replace(">","›").replace("#","").replace("](","] (").replace("! [","[")
    return s if len(s)<=limite else s[:limite-1]+"…"


def margen(ingreso,costo):
    if ingreso is None or costo is None:
        return "[SUPUESTO] No estimable con datos confirmados"
    utilidad=ingreso-costo
    return f"{clp(utilidad)} / {porcentaje(100*utilidad/ingreso) if ingreso else 'margen no calculable'}"


def renderizar(d, analisis=None, origen="local", compacto=False):
    a=analisis or diagnostico_local(d)
    e=d["escenario"]
    nivel_local,_=riesgo_local(d)
    nivel=NIVELES[max(NIVELES.index(nivel_local),NIVELES.index(a["nivel"]))]
    # Cobertura conservadora de cuatro campos básicos; sin evidencia detallada no supera 48%.
    confianza=12*sum((d["presupuesto"]>0, d["gasto"]>0, e is not None, d["ingreso"] is not None))
    if e:
        fuga=f"{clp(e['exceso_base'])} / {porcentaje(e['pct_base'])} (proyección sin medida); real acumulado {clp(d['exceso'])} / {porcentaje(d['sobrecosto_pct'])}"
        costo=f"{clp(e['sin_medida'])} (final proyectado sin medida)"
        ahorro=f"{clp(e['neto'])} neto estimado: {e['medida']}" if e["neto"]>=0 else f"{efecto(e)}"
        ahorro+=f"; sobrecosto con medida {clp(e['exceso_medida'])} / {porcentaje(e['pct_medida'])}"
        actual=margen(d["ingreso"],e["sin_medida"])
        optimizado=margen(d["ingreso"],e["con_medida"])
    else:
        fuga=f"No estimable; exceso acumulado {clp(d['exceso'])} / {porcentaje(d['sobrecosto_pct'])}"
        costo=f"{clp(d['gasto'])} acumulado; final no estimado"
        ahorro="[SUPUESTO] Por cuantificar"
        actual=optimizado="[SUPUESTO] No estimable sin costo final"
    filas=[]
    for k,n in zip(CLAVES,AREAS):
        x=a["areas"][k]
        filas.append(f"| {n} | {x['puntaje']} | {limpio(x['riesgo'],85 if compacto else 115)} | {limpio(x['solucion'],95 if compacto else 132)} |")
    fuente="IA + cálculo local" if origen=="ia" else "Reglas locales (sin IA)"
    salida="\n".join([
        "## 1. Semáforo de Riesgo y Predicción",
        f"- Nivel de riesgo de sobrecosto: {nivel}",
        f"- Confianza del diagnóstico: {confianza}% (orientativa por cobertura de datos básicos; sin calibración estadística)",
        f"- Sobrecosto o fuga probable: {fuga}",
        f"- Problema principal predicho: {limpio(a['problema'],180 if compacto else 280)}","",
        "## 2. Evaluación por Partidas y Áreas (Escala 1 a 4)",
        "| Partida / Área | Puntaje (1-4) | Riesgo predicho / Fuga | Solución técnica o de gestión |",
        "| :--- | :--- | :--- | :--- |",*filas,"",
        "## 3. Simulación de Ganancia (Actual vs. Optimizado)",
        f"- Costo total reportado: {costo}",
        f"- Ingreso / presupuesto de venta: {clp(d['ingreso'])+' (CLP, base fiscal declarada equivalente)' if d['ingreso'] is not None else '[SUPUESTO] No informado; no usar presupuesto de costos como venta'}",
        f"- Utilidad y margen actuales: {actual}",
        f"- Ahorro proyectado (sin perder calidad): {ahorro}",
        f"- Utilidad y margen proyectados: {optimizado}","",
        "## 4. Plan de Acción Priorizado",
        f"- Alta prioridad (0-7 días): {limpio(a['alta'],145 if compacto else 200)}",
        f"- Media prioridad (8-30 días): {limpio(a['media'],145 if compacto else 200)}",
        f"- Baja prioridad / estructural: {limpio(a['baja'],145 if compacto else 200)}","",
        "## 5. Metodología Aplicada y Datos Faltantes",
        f"- Cómo se predijo el problema: B{d['etapa']} · {fuente}. {limpio(a['metodologia'],160 if compacto else 230)} Sobrecosto = exceso/presupuesto × 100; utilidad = venta − costo; margen = utilidad/venta × 100. Escala 1 bajo–4 crítico; 2 preventivo sin evidencia. Proyección, no garantía.",
        f"- Datos faltantes para afinar el modelo: {limpio(a['faltantes'],190 if compacto else 260)}",
    ])

    return renderizar(d,a,origen,True) if len(salida)>3900 and not compacto else salida
