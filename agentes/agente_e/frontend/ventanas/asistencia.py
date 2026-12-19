from ..estilo import Vista, etiqueta


class Asistencia(Vista):
    def __init__(self):
        super().__init__("Mi asistencia")
        self.resultado = etiqueta("", "dato")
        self.registro = etiqueta("", "registro")
        self.agregar(self.resultado, self.registro)
        self.columna.addStretch()
    def mostrar_registro(self, estado, registro):
        self.resultado.setText(estado)
        self.registro.setText(registro)
