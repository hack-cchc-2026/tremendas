from comun.ventana import Ventana


class VentanaA(Ventana):
    titulo = "Dirección de obra"
    seccion = "Último informe recibido por área"
    accion = "Enviar directiva"
    detalle = "Escribe una instrucción para el equipo"

    def crear_panel(self):
        self.informes = {}
        for rol, nombre in zip("BCD", ["Avance", "Costos", "Seguridad"]):
            self.informes[rol] = self.indicador(nombre, "Sin informes")

    def recibir_mensaje(self, msg):
        super().recibir_mensaje(msg)
        origen = msg["origen"]
        self.informes[origen[0]].setText(origen + " · " + msg["cuerpo"][:70])

    def resumen(self):
        return "Directiva"
