from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QSpinBox, QCheckBox, QFormLayout, QHBoxLayout
from ..estilo import Pagina, tarjeta, texto, boton


class RiesgosDotacion(Pagina):
    evaluar = pyqtSignal(int,int,int,bool,int)
    reportar = pyqtSignal(int,int,int,bool,int)

    def __init__(self):
        super().__init__("Riesgos de dotación", "Evalúa la falta de trabajadores de tu etapa y comunica medidas propuestas a Dirección.")
        self.caja.addWidget(texto("Registra cifras confirmadas por el responsable. La asistencia de E aún no está integrada.", "demo"))
        card,l = tarjeta()
        form=QFormLayout()
        self.requerida,self.minima,self.disponible=(QSpinBox() for _ in range(3))
        for campo in (self.requerida,self.minima,self.disponible):
            campo.setRange(0,100000)
        self.requerida.setSpecialValueText("Sin informar")
        self.minima.setSpecialValueText("Sin informar")
        self.disponible.setSpecialValueText("0 · Sin personal")
        self.disponible.setValue(0)
        form.addRow("Dotación requerida",self.requerida)
        form.addRow("Mínimo operativo validado",self.minima)
        form.addRow("Trabajadores disponibles",self.disponible)
        self.detenida=QCheckBox("La etapa está efectivamente detenida")
        form.addRow(self.detenida)
        self.atraso_previsto=QSpinBox()
        self.atraso_previsto.setRange(-1,9999)
        self.atraso_previsto.setSpecialValueText("Sin estimación confirmada")
        self.atraso_previsto.setValue(-1)
        form.addRow("Atraso total previsto (días)",self.atraso_previsto)
        form.addRow(texto("Incluye el atraso ya registrado; no sumes dos veces los mismos días."))
        self.confirmar=QCheckBox("Confirmo que las cifras corresponden a la jornada actual")
        form.addRow(self.confirmar)
        l.addLayout(form)
        fila=QHBoxLayout()
        self.calcular=boton("Evaluar riesgo","primario")
        self.enviar=boton("Reportar a Dirección")
        self.enviar.setEnabled(False)
        fila.addWidget(self.calcular);fila.addWidget(self.enviar);l.addLayout(fila)
        self.calcular.clicked.connect(lambda:self.emitir(self.evaluar))
        self.enviar.clicked.connect(lambda:self.emitir(self.reportar))
        self.caja.addWidget(card)
        resultado,r=tarjeta()
        self.estado=texto("Sin evaluación","h")
        self.detalle=texto("Completa la dotación requerida, mínima y disponible.")
        r.addWidget(self.estado);r.addWidget(self.detalle)
        self.caja.addWidget(resultado);self.caja.addStretch()
        for c in (self.requerida,self.minima,self.disponible,self.atraso_previsto):
            c.valueChanged.connect(self.invalidar)
        self.detenida.toggled.connect(self.invalidar)
        self.confirmar.toggled.connect(self.invalidar)

    def invalidar(self,*_):
        self.enviar.setEnabled(False)
        self.estado.setText("Evaluación pendiente")
        self.detalle.setText("Evalúa nuevamente las cifras confirmadas.")

    def emitir(self,senal):
        if not self.confirmar.isChecked():
            self.estado.setText("Confirma las cifras de la jornada.")
            return
        senal.emit(self.requerida.value(),self.minima.value(),self.disponible.value(),self.detenida.isChecked(),self.atraso_previsto.value())

    def mostrar(self,r):
        self.estado.setText(r["nivel"]+" · "+r["titulo"])
        self.detalle.setText(f"Brecha: {r['brecha']} trabajadores · Avance {r['avance']:.1f}% · Atraso registrado {r['atraso']} días · Pronóstico: "+(str(r["atraso_previsto"])+" días" if r["atraso_previsto"] is not None else "sin estimar")+"\n\n"+
                            "\n\n".join(f"{i}. {rol}: {accion}" for i,(rol,accion) in enumerate(r["acciones"],1)))
        self.enviar.setEnabled(True)

    def error(self,texto):
        self.estado.setText(texto)
        self.enviar.setEnabled(False)
