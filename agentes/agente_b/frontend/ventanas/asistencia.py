from ..estilo import Pagina, texto
from .trabajadores import tabla_equipo


class Asistencia(Pagina):
    def __init__(self):
        super().__init__("Asistencia", "Jornada de ejemplo   ·   Entrada prevista a las 08:00")
        self.caja.addWidget(texto("Demostración · Los registros de E aún no están conectados a esta vista.", "demo"))
        self.caja.addWidget(tabla_equipo(["Trabajador","Entrada","Estado"], (0,4,2)))
        self.caja.addStretch()
