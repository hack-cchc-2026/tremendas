"""Impacto económico de atrasos y desperdicios en CLP, con supuestos explícitos."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from comun.costos import monto, clp, porcentaje

def entero(valor, limite):
    if type(valor) is not int or not 0 <= valor <= limite:
        raise ValueError("Ingresa valores enteros no negativos dentro del rango.")
    return valor

def cantidad(valor):
    try:
        d = Decimal(str(valor))
    except (InvalidOperation, ValueError):
        raise ValueError("Cantidad de material inválida.")
    if not d.is_finite() or not 0 <= d <= 1_000_000 or d != d.quantize(Decimal("0.001")):
        raise ValueError("Cantidad inválida: máximo 1.000.000 y tres decimales.")
    return d

def pesos(valor):
    return int(valor.quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def calcular(presupuesto, gasto, pendiente, dias_reales, dias_futuros, mano_obra,
             equipos, generales, materiales, evitar_atraso, evitar_merma, implementar):
    p, g, pendiente, mano_obra, equipos, generales, implementar = map(
        monto, (presupuesto, gasto, pendiente, mano_obra, equipos, generales, implementar))
    dias_reales = entero(dias_reales, 9999)
    dias_futuros = entero(dias_futuros, 9999)
    evitar_atraso, evitar_merma = entero(evitar_atraso, 100), entero(evitar_merma, 100)
    if not p:
        raise ValueError("Ingresa el presupuesto aprobado de la etapa.")
    if not isinstance(materiales, list) or len(materiales) > 20:
        raise ValueError("Máximo 20 materiales.")
    filas = []
    for material in materiales:
        nombre = str(material.get("nombre", "")).strip()
        real, futuro = cantidad(material["real"]), cantidad(material["futuro"])
        precio = monto(material["precio"])
        if not (real or futuro):
            continue
        if not nombre or len(nombre) > 60 or precio == 0:
            raise ValueError("Cada merma debe tener material/unidad y costo unitario positivo.")
        filas.append(dict(nombre=nombre, real=str(real), futuro=str(futuro), precio=precio,
                          perdida_real=pesos(real*precio), perdida_futura=pesos(futuro*precio)))
    dia = mano_obra + equipos + generales
    if (dias_reales or dias_futuros) and not dia:
        raise ValueError("Ingresa costos incrementales diarios para valorar los atrasos.")
    atraso_real, atraso_futuro = dias_reales*dia, dias_futuros*dia
    merma_real = sum(f["perdida_real"] for f in filas)
    merma_futura = sum(f["perdida_futura"] for f in filas)
    perdida_real = atraso_real + merma_real
    if perdida_real > g:
        raise ValueError("Las pérdidas históricas deben estar incluidas en el gasto acumulado; revisa los datos.")
    perdida_futura = atraso_futuro + merma_futura
    ahorro_atraso = atraso_futuro*evitar_atraso//100
    ahorro_merma = merma_futura*evitar_merma//100
    ahorro_bruto = ahorro_atraso + ahorro_merma
    ahorro_neto = ahorro_bruto - implementar
    final_base = g + pendiente + perdida_futura
    final_medida = final_base - ahorro_bruto + implementar
    acciones = []
    if atraso_real or atraso_futuro:
        acciones.append("Planificación y Costos: revisar la ruta de actividades, restricciones y dotación; coordinar recuperación o reprogramación aprobada; comprobar días realmente evitados y costos incrementales.")
    if merma_real or merma_futura:
        acciones.append("Compras y Bodega: controlar recepción, almacenamiento, cubicaciones, cortes y devoluciones; registrar mermas por material y sus causas; comprobar consumo y costo por unidad.")
    if ahorro_neto <= 0 and implementar:
        acciones.append("Dirección y Costos: revisar costo/beneficio antes de comprometer la medida; no eliminar controles obligatorios de seguridad o calidad.")
    if not acciones:
        acciones.append("Mantener control semanal de plazos, cantidades, APU y gasto real; no registrar ahorros sin evidencia.")
    return dict(presupuesto=p,gasto=g,pendiente=pendiente,dias_reales=dias_reales,dias_futuros=dias_futuros,
                mano_obra=mano_obra,equipos=equipos,generales=generales,costo_dia=dia,materiales=filas,
                atraso_real=atraso_real,atraso_futuro=atraso_futuro,merma_real=merma_real,merma_futura=merma_futura,
                perdida_real=perdida_real,perdida_futura=perdida_futura,ahorro_atraso=ahorro_atraso,ahorro_merma=ahorro_merma,
                evitar_atraso=evitar_atraso,evitar_merma=evitar_merma,implementar=implementar,
                ahorro_bruto=ahorro_bruto,ahorro_neto=ahorro_neto,final_base=final_base,final_medida=final_medida,
                exceso_base=max(0,final_base-p),exceso_medida=max(0,final_medida-p),
                acciones=acciones)

def texto(r, etapa, origen="Manual"):
    f = clp
    lineas = [
        f"IMPACTO ECONÓMICO · B{etapa}", f"Fuente de días: {origen}. Valores estimados en CLP.",
        "1. Pérdidas históricas (incluidas en el gasto acumulado; no se vuelven a sumar).",
        f"Atrasos: {r['dias_reales']} días × {f(r['costo_dia'])}/día = {f(r['atraso_real'])}",
        f"Desperdicios: {f(r['merma_real'])} · Total histórico: {f(r['perdida_real'])}",
        "2. Costos futuros evitables (adicionales al pendiente normal).",
        f"Atraso adicional: {r['dias_futuros']} días = {f(r['atraso_futuro'])}",
        f"Merma futura: {f(r['merma_futura'])} · Fuga futura total: {f(r['perdida_futura'])}",
    ]
    for m in r["materiales"]:
        lineas.append(f"- {m['nombre']}: {m['real']} / {m['futuro']} unidades real/futura × {f(m['precio'])}; pérdidas {f(m['perdida_real'])} / {f(m['perdida_futura'])}.")
    lineas += [
        "3. Proyección y optimización.",
        f"Presupuesto {f(r['presupuesto'])} · Gasto a la fecha {f(r['gasto'])} · Pendiente normal {f(r['pendiente'])}",
        f"Sin medidas: {f(r['final_base'])} · Sobrecosto {f(r['exceso_base'])} ({porcentaje(100*r['exceso_base']/r['presupuesto'])})",
        f"Reducciones estimadas: atrasos {r['evitar_atraso']}%, merma {r['evitar_merma']}%; ahorro bruto {f(r['ahorro_bruto'])}",
        f"Implementar {f(r['implementar'])} · Ahorro neto {f(r['ahorro_neto'])}",
        f"Con medidas: {f(r['final_medida'])} · Sobrecosto {f(r['exceso_medida'])} ({porcentaje(100*r['exceso_medida']/r['presupuesto'])})",
        "4. Prevención y verificación.", *["- "+a for a in r["acciones"]],
        "Supuestos: costos diarios incrementales y mermas no duplicados entre sí ni en el pendiente. Pérdidas ya incurridas no recuperables; ahorro futuro no garantizado. Validar precios, IVA, plazo, seguridad y calidad.",
    ]
    return "\n".join(lineas)
