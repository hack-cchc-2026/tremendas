"""Simulación de fechas relativas para la Gantt secuencial existente."""
import hashlib
import json


def huella(carta):
    datos = [(a.responsable, a.nombre, a.duracion_estimada_dias,
              a.atraso_dias, a.atraso_programado_dias, a.avance)
             for a in carta.actividades]
    return hashlib.sha256(json.dumps(datos, ensure_ascii=False).encode()).hexdigest()


def proponer(carta, etapa, atraso_total):
    if type(atraso_total) is not int or not 0 <= atraso_total <= 9999:
        raise ValueError("Confirma el atraso total previsto (0 a 9999 días).")
    actividades = carta.actividades
    indice = next((i for i,a in enumerate(actividades) if a.responsable == etapa), None)
    if indice is None:
        raise ValueError("La etapa ya no está activa en esta obra.")
    a = actividades[indice]
    if a.avance >= 100:
        raise ValueError("La etapa está completada; no se puede desplazar.")
    if atraso_total < a.atraso_dias:
        raise ValueError("El pronóstico no puede ser inferior al atraso registrado.")
    if any(not x.duracion_estimada_dias for x in actividades):
        raise ValueError("Completa la duración de todas las etapas antes de reprogramar.")
    if any(x.avance > 0 for x in actividades[indice+1:]):
        raise ValueError("Hay etapas posteriores iniciadas. Requiere revisión de dependencias; no se desplazan automáticamente.")
    if atraso_total == a.atraso_proyectado:
        raise ValueError("La Gantt ya contempla ese atraso total.")
    filas = []
    actual = nuevo = 1
    for x in actividades:
        dias = x.duracion_estimada_dias
        anterior = x.atraso_proyectado
        proyectado = atraso_total if x.responsable == etapa else anterior
        fin_actual = actual + dias + anterior - 1
        fin_nuevo = nuevo + dias + proyectado - 1
        filas.append(dict(etapa=x.responsable, nombre=x.nombre, inicio=actual, fin=fin_actual,
                          nuevo_inicio=nuevo, nuevo_fin=fin_nuevo, dias=dias,
                          atraso_actual=anterior, atraso_nuevo=proyectado,
                          avance=x.avance))
        actual, nuevo = fin_actual+1, fin_nuevo+1
    return dict(etapa=etapa, atraso_total=atraso_total, huella=huella(carta), filas=filas,
                total_actual=actual-1, total_nuevo=nuevo-1, diferencia=nuevo-actual)
