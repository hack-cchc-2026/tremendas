from PyQt6.QtWidgets import QLineEdit, QHBoxLayout
from ..estilo import Pagina, boton, tarjeta, texto


class Asistente(Pagina):
    def __init__(self):
        super().__init__("Asistente IA", "Planificación y apoyo en terreno")
        self.caja.addWidget(texto("Demostración · Las sugerencias son ejemplos. IA y micrófono sin conexión.", "demo"))
        card, l = tarjeta()
        self.tema = texto("Posible atraso en cableado", "h")
        self.consejo = texto("El cableado podría retrasarse dos días. Revisa si hay personal disponible en ductos antes de reasignar tareas.")
        l.addWidget(self.tema)
        l.addWidget(self.consejo)
        for titulo, ejemplo in (
            ("Revisar atraso", "Contrasta el avance registrado con el plazo de la etapa y revisa los materiales pendientes."),
            ("Distribuir personal", "Dos trabajadores terminaron los ductos. Confirma que cuenten con la especialidad necesaria para apoyar en cableado."),
            ("Preparar informe", "Ejemplo de borrador · Se completó la instalación de ductos. Quedan pendientes el cableado y las pruebas finales.")):
            opcion = boton(titulo)
            opcion.clicked.connect(lambda _, t=titulo, e=ejemplo: self.mostrar(t,e))
            l.addWidget(opcion)
        self.caja.addWidget(card)
        fila = QHBoxLayout()
        entrada = QLineEdit()
        entrada.setPlaceholderText("Escribe una consulta…")
        for w in (entrada, boton("Micrófono"), boton("Enviar")):
            w.setEnabled(False)
            fila.addWidget(w)
        self.caja.addLayout(fila)
        self.caja.addStretch()

    def mostrar(self, titulo, ejemplo):
        self.tema.setText(titulo)
        self.consejo.setText(ejemplo)
