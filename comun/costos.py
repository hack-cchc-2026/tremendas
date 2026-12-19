"""Control de costos de obra y simulaciones deterministas en CLP."""
MAX_MONTO = 2_147_483_647
MEDIDAS = ("Refuerzo de cuadrilla", "Redistribución de personal",
           "Reprogramación de actividades", "Optimización de compras", "Otra medida")


def monto(valor):
    if type(valor) is not int or not 0 <= valor <= MAX_MONTO:
        raise ValueError("Ingresa montos enteros no negativos dentro del rango permitido.")
    return valor


def clp(valor):
    return "$" + f"{valor:,}".replace(",", ".")


def porcentaje(valor):
    return "No calculable (sin presupuesto)" if valor is None else f"{valor:.2f}".replace(".", ",") + "%"


def indicadores(presupuesto, gasto):
    p, g = monto(presupuesto), monto(gasto)
    exceso = max(0, g-p)
    return dict(presupuesto=p, gasto=g, saldo=p-g, exceso=exceso,
                sobrecosto_pct=100*exceso/p if p else None,
                consumo_pct=100*g/p if p else None)


def simular(presupuesto, gasto, pendiente, medida, costo, ahorro):
    base = indicadores(presupuesto, gasto)
    pendiente, costo, ahorro = map(monto, (pendiente, costo, ahorro))
    if medida not in MEDIDAS:
        raise ValueError("Selecciona una medida.")
    if ahorro > pendiente:
        raise ValueError("El ahorro no puede superar el gasto futuro pendiente.")
    sin_medida = gasto + pendiente
    con_medida = gasto + pendiente + costo - ahorro
    exceso_base = max(0, sin_medida-presupuesto)
    exceso_medida = max(0, con_medida-presupuesto)
    pct_base = 100*exceso_base/presupuesto if presupuesto else None
    pct_medida = 100*exceso_medida/presupuesto if presupuesto else None
    neto = ahorro-costo
    return dict(**base, pendiente=pendiente, medida=medida, costo=costo, ahorro=ahorro,
                sin_medida=sin_medida, con_medida=con_medida,
                exceso_base=exceso_base, exceso_medida=exceso_medida,
                pct_base=pct_base, pct_medida=pct_medida,
                diferencia_pp=pct_base-pct_medida if presupuesto else None,
                neto=neto)


def efecto(r):
    n = r["neto"]
    if n > 0:
        return "Ahorro neto estimado de " + clp(n)
    if n < 0:
        return "Costo adicional neto estimado de " + clp(-n)
    return "Sin diferencia económica estimada"


def texto_simulacion(r):
    pp = r["diferencia_pp"]
    cambio = "No calculable sin presupuesto" if pp is None else f"{pp:+.2f}".replace(".", ",") + " puntos porcentuales (base menos medida)"
    return (
        f"Medida evaluada: {r['medida']} (escenario, no aprobado)\n"
        f"Gasto futuro sin medida: {clp(r['pendiente'])}\n"
        f"Costo de implementar: {clp(r['costo'])}\n"
        f"Ahorro futuro bruto estimado: {clp(r['ahorro'])}\n"
        f"Sin medida = gasto acumulado + pendiente = {clp(r['sin_medida'])}\n"
        f"Con medida = gasto acumulado + pendiente + costo − ahorro = {clp(r['con_medida'])}\n"
        f"Sobrecosto proyectado sin medida: {clp(r['exceso_base'])} ({porcentaje(r['pct_base'])})\n"
        f"Sobrecosto proyectado con medida: {clp(r['exceso_medida'])} ({porcentaje(r['pct_medida'])})\n"
        f"{efecto(r)}. Variación del sobrecosto: {cambio}.\n"
        "El ahorro corresponde exclusivamente a costos futuros evitables. No modifica el gasto ya registrado. "
        "Los supuestos requieren validación de Costos, Planificación y Dirección."
    )


def informe(etapa, p, g, escenario=None):
    r = indicadores(p,g)
    saldo = "Exceso" if r["saldo"] < 0 else "Saldo disponible"
    actual = (f"INFORME DE CONTROL DE COSTOS · B{etapa}\n"
              f"Moneda: CLP\n\n"
              f"1. SITUACIÓN ACUMULADA\n"
              f"Presupuesto aprobado: {clp(p)}\n"
              f"Gasto acumulado: {clp(g)}\n"
              f"{saldo}: {clp(abs(r['saldo']))}\n"
              f"Consumo del presupuesto: {porcentaje(r['consumo_pct'])}\n"
              f"Sobrecosto real: {clp(r['exceso'])} ({porcentaje(r['sobrecosto_pct'])})\n"
              "Fórmula: máximo(gasto − presupuesto, 0) ÷ presupuesto × 100. "
              "El consumo bajo 100% no implica necesariamente ahorro final: puede quedar trabajo por ejecutar.\n\n"
              "2. SIMULACIÓN DE MEDIDAS\n")
    return actual + (texto_simulacion(escenario) if escenario is not None else
                     "Sin escenario evaluado. No se proyecta el costo final sin una estimación del gasto pendiente.\n") + (
                     "\n\n3. ACCIÓN PROPUESTA\n"
                     "Revisar desviaciones, comprobar cantidades y precios pendientes, "
                     "validar el costo y el efecto de la medida antes de comprometer recursos.")
