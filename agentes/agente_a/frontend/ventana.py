from .ventanas.planificacion import CartaGanttObra
from comun.ventana import Ventana


class VentanaA(Ventana):
    titulo = "Dirección de obra"
    seccion = "Último informe recibido por área"
    accion = "Enviar directiva"
    detalle = "Escribe una instrucción para el equipo"

    def __init__(self, ident):
        super().__init__(ident)
        self.planificacion = CartaGanttObra(self)
        self.pila.addWidget(self.planificacion)
        self.resize(min(990, self.screen().availableGeometry().width() - 32), self.height())

    def crear_panel(self):
        self.informes = {}
        for rol, nombre in zip("BCD", ["Avance", "Costos", "Seguridad"]):
            self.informes[rol] = self.indicador(nombre, "Sin informes")


    def mostrar_informe(self, rol, texto):
        self.informes[rol].setText(texto)
