"""Evaluación determinista de riesgo de dotación. No mide asistencia ni ejecuta acciones."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Dotacion:
    requerida: int
    minima: int
    disponible: int
    detenida: bool

    def __post_init__(self):
        if not all(type(n) is int and 0 <= n <= 100000 for n in
                   (self.requerida, self.minima, self.disponible)):
            raise ValueError("Indica cantidades enteras válidas.")
        if not 1 <= self.minima <= self.requerida:
            raise ValueError("La dotación mínima debe estar entre 1 y la requerida.")
        if type(self.detenida) is not bool:
            raise ValueError("Confirma si la etapa está detenida.")

    def datos(self):
        return dict(requerida=self.requerida, minima=self.minima,
                    disponible=self.disponible, detenida=self.detenida)

    @classmethod
    def desde_datos(cls, datos):
        return cls(datos["requerida"], datos["minima"], datos["disponible"], datos["detenida"])


def evaluar(dotacion, avance, atraso):
    """Devuelve una propuesta, no una autorización. El mínimo lo valida el responsable."""
    d = dotacion
    brecha = max(0, d.requerida-d.disponible)
    minimo_falta = max(0, d.minima-d.disponible)
    if avance >= 100:
        if d.detenida:
            nivel, titulo = "REVISAR", "Avance completo y detención declarada: verificar"
            acciones = [("Planificación","Confirma si la etapa terminó o queda trabajo pendiente; corrige el avance antes de programar personal.")]
        else:
            nivel, titulo = "CERRADO", "Etapa completada"
            acciones = [("Planificación","Valida el cierre de la etapa y la disponibilidad del personal para futuras actividades.")]
    elif d.disponible < d.minima:
        nivel = "CRÍTICO"
        titulo = "Paralización reportada" if d.detenida else ("Sin trabajadores disponibles" if d.disponible==0 else "Dotación inferior al mínimo")
        acciones = [
            ("Planificación",f"Confirma la dotación presente y las especialidades. Faltan {minimo_falta} personas para el mínimo declarado y {brecha} para la dotación requerida."),
            ("Dirección","No autorizar el reinicio por debajo del mínimo validado. Consultar disponibilidad de una cuadrilla de reemplazo competente sin desatender otras etapas."),
            ("Planificación","Identificar tareas independientes que sí puedan ejecutarse con personal autorizado y recursos disponibles; verificar sus precedencias."),
            ("Costos","Comparar el costo de una cuadrilla de refuerzo, apoyo externo autorizado y reprogramación antes de comprometer recursos."),
            ("Prevención","Validar inducciones, competencias, condiciones del frente y controles antes de reasignar o reiniciar trabajos."),
            ("Dirección","Revisar plazos y transmitir la nueva programación solo cuando se confirmen recursos y restricciones.")]
    elif d.detenida:
        nivel, titulo = "ALTO", "Etapa detenida; el mínimo declarado está cubierto"
        acciones = [
            ("Planificación","Confirmar la causa de la detención: especialidades faltantes, materiales, permisos, equipos o precedencias. No atribuirla solo a dotación."),
            ("Dirección","Definir una recuperación con el responsable y Prevención; actualizar la Gantt tras validar el nuevo plazo.")]
    elif brecha:
        nivel, titulo = "ALTO", "Dotación parcial: riesgo de menor rendimiento"
        acciones = [
            ("Planificación",f"Faltan {brecha} personas respecto de la dotación requerida. Verificar especialidades y rendimiento real."),
            ("Dirección","Evaluar refuerzo temporal y priorización de actividades que no comprometan otros frentes."),
            ("Prevención","Validar que la dotación y competencias permitan el trabajo programado."),
            ("Planificación","Revisar el plazo con mediciones reales; no estimar atrasos proporcionales al número de personas sin datos de productividad.")]
    else:
        nivel, titulo = "CONTROLADO", "Dotación requerida cubierta"
        acciones = [("Planificación","Comprobar especialidades y avance durante el turno; registrar cambios de dotación o nuevas detenciones.")]
        if atraso:
            acciones.append(("Planificación","Hay atraso registrado pese a la dotación cubierta; investigar otras causas y validar recuperación."))
    return dict(nivel=nivel,titulo=titulo,brecha=brecha,minimo_falta=minimo_falta,
                avance=avance,atraso=atraso,acciones=acciones,**d.datos())
