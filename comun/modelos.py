from dataclasses import dataclass, field, asdict
from datetime import datetime
from uuid import uuid4


def estado_avance(avance):
    if not 0 <= avance <= 100:
        raise ValueError("El avance debe estar entre 0 y 100")
    if avance == 100:
        return "completada"
    return "en curso" if avance else "pendiente"


@dataclass
class Obrero:
    id: str
    nombre: str = ""
    oficio: str = ""
    disponible: bool = True


@dataclass
class Meta:
    nombre: str
    avance: float = 0

    def __post_init__(self):
        estado_avance(self.avance)

    @property
    def estado(self):
        return estado_avance(self.avance)


@dataclass
class Reportes:
    autor: str
    descripcion: str
    etapa: str = ""
    estado: str = "abierto"
    prioridad: str = "media"
    id: str = field(default_factory=lambda: uuid4().hex)
    fecha: str = field(default_factory=lambda: datetime.now().astimezone().isoformat())

    def __post_init__(self):
        if not self.descripcion.strip():
            raise ValueError("Falta la descripción")
        if self.prioridad not in ("baja", "media", "alta", "urgente"):
            raise ValueError("Prioridad inválida")
        if self.estado not in ("abierto", "en revisión", "cerrado"):
            raise ValueError("Estado inválido")

    def datos(self):
        return dict(asdict(self), tipo=type(self).__name__)


@dataclass
class AccidenteLaboral(Reportes):
    obrero: Obrero | None = None
    lesion: str = ""
    prioridad: str = "alta"


@dataclass
class IncidenteLaboral(Reportes):
    obrero: Obrero | None = None
    medida_preventiva: str = ""


@dataclass
class RiesgoLaboral(Reportes):
    obrero: Obrero | None = None
    ubicacion: str = ""


@dataclass
class EvaluacionSeguridad(Reportes):
    gravedad: str = "Por evaluar"
    costo_estimado: int = 0
    reporte_origen: str = ""


@dataclass
class ReporteEconomico(Reportes):
    presupuesto: int = 0
    gasto: int = 0
    simulacion: dict | None = None

    def datos(self):
        from comun.costos import indicadores
        return dict(super().datos(), **indicadores(self.presupuesto, self.gasto))


@dataclass
class Actividad:
    nombre: str
    responsable: str
    duracion_estimada_dias: int | None = None
    atraso_dias: int = 0
    avance_manual: float = 0
    metas: list[Meta] = field(default_factory=list)
    reportes: list[Reportes] = field(default_factory=list)
    obreros: list[Obrero] = field(default_factory=list)
    atraso_programado_dias: int = 0

    def __post_init__(self):
        estado_avance(self.avance_manual)
        if self.atraso_dias < 0 or self.atraso_programado_dias < 0 or (self.duracion_estimada_dias is not None
                                    and self.duracion_estimada_dias < 0):
            raise ValueError("Los plazos no pueden ser negativos")

    @property
    def atraso_proyectado(self):
        return max(self.atraso_dias, self.atraso_programado_dias)

    @property
    def avance(self):
        if not self.metas:
            return self.avance_manual
        return sum(m.avance for m in self.metas) / len(self.metas)

    @property
    def estado(self):
        return estado_avance(self.avance)

    def datos(self):
        datos = asdict(self)
        datos["metas"] = [dict(asdict(m), estado=m.estado) for m in self.metas]
        datos["reportes"] = [r.datos() for r in self.reportes]
        return dict(datos, avance=self.avance, estado=self.estado)


@dataclass
class ReporteActividad(Reportes):
    avance: float = 0
    atraso_dias: int = 0
    duracion_estimada_dias: int | None = None
    metas: list[Meta] = field(default_factory=list)

    def datos(self):
        return dict(super().datos(), estado_actividad=estado_avance(self.avance),
                    metas=[dict(asdict(m), estado=m.estado) for m in self.metas])


@dataclass
class Directiva(Reportes):
    destinatario: str = ""


@dataclass
class CartaGantt:
    actividades: list[Actividad] = field(default_factory=list)

    def tramos(self):
        """Días consecutivos desde el inicio de la obra. Sin estimación se reserva un día."""
        inicio = 1
        for actividad in self.actividades:
            dias = actividad.duracion_estimada_dias or 1
            yield actividad, inicio, dias
            inicio += dias + actividad.atraso_proyectado

    @classmethod
    def desde_datos(cls, filas):
        actividades = []
        for fila in filas:
            actividades.append(Actividad(
                nombre=fila["nombre"], responsable=fila["responsable"],
                duracion_estimada_dias=fila["duracion_estimada_dias"],
                atraso_dias=fila["atraso_dias"], avance_manual=fila["avance_manual"],
                atraso_programado_dias=fila.get("atraso_programado_dias", 0),
                metas=[Meta(m["nombre"], m["avance"]) for m in fila["metas"]]))
        return cls(actividades)

