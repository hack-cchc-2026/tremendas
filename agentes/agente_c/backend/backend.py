from PyQt6.QtCore import pyqtSignal,QObject,QRunnable,QThreadPool
from comun import modelos, costos, impacto_costos, diagnostico_costos as diagnostico, ia_costos


class FinAnalisis(QObject):
    terminado=pyqtSignal(int,object,str)

class TrabajoAnalisis(QRunnable):
    def __init__(self,numero,datos):
        super().__init__();self.numero=numero;self.datos=datos;self.senales=FinAnalisis()
    def run(self):
        try:
            a=ia_costos.analizar(self.datos)
            self.senales.terminado.emit(self.numero,a,"")
        except ValueError as error:
            self.senales.terminado.emit(self.numero,None,str(error)[:180] if not isinstance(error, __import__("json").JSONDecodeError) else "Respuesta IA inválida.")
        except Exception:
            self.senales.terminado.emit(self.numero,None,"No se pudo completar el análisis IA.")
from comun.backend import BackendInformes


class BackendC(BackendInformes):
    titulo = "Control de costos"
    montos = pyqtSignal(int, int)
    balance = pyqtSignal(str)
    exceso = pyqtSignal(bool)
    indicadores = pyqtSignal(dict)
    contexto = pyqtSignal(dict)
    resultado = pyqtSignal(dict)
    error_simulacion = pyqtSignal(str)
    contexto_impacto=pyqtSignal(dict)
    gantt_costos=pyqtSignal(dict)
    resultado_impacto=pyqtSignal(str)
    error_impacto=pyqtSignal(str)
    contexto_analisis=pyqtSignal(str)
    estado_analisis=pyqtSignal(str,bool)

    def __init__(self, ident):
        super().__init__(ident)
        self.etapa = 1
        self.valores = {}
        self.escenarios = {}
        self.impactos = {}
        self.numero_analisis=0
        self.analisis_pendiente=None

    def cambiar_etapa(self, etapa):
        self.etapa = etapa
        p, g = self.valores.get(etapa, (0, 0))
        self.montos.emit(p, g)
        self.actualizar(p, g)

    def actualizar(self, presupuesto, gasto):
        r = costos.indicadores(presupuesto, gasto)
        if self.valores.get(self.etapa) != (presupuesto, gasto):
            self.escenarios.pop(self.etapa, None)
            self.impactos.pop(self.etapa, None)
        self.valores[self.etapa] = (presupuesto, gasto)
        saldo = r["saldo"]
        estado = "Exceso" if saldo < 0 else "Disponible"
        self.saldo = estado + " " + costos.clp(abs(saldo))
        self.balance.emit(self.saldo)
        self.exceso.emit(saldo < 0)
        self.indicadores.emit(r)

    def iniciar(self):
        super().iniciar()
        self.cambiar_etapa(1)

    def abrir_simulacion(self):
        p, g = self.valores[self.etapa]
        self.contexto.emit(dict(etapa=self.etapa, presupuesto=p, gasto=g,
                                escenario=self.escenarios.get(self.etapa)))
        self.navegar.emit("simulacion")

    def invalidar_simulacion(self):
        self.escenarios.pop(self.etapa, None)

    def simular(self, pendiente, medida, costo, ahorro):
        self.invalidar_simulacion()
        p, g = self.valores[self.etapa]
        try:
            r = costos.simular(p, g, pendiente, medida, costo, ahorro)
        except ValueError as error:
            self.error_simulacion.emit(str(error))
            return
        self.escenarios[self.etapa] = r
        self.resultado.emit(r)

    def abrir_impacto(self):
        p,g=self.valores[self.etapa]
        registro=self.impactos.get(self.etapa)
        self.contexto_impacto.emit(dict(etapa=self.etapa,presupuesto=p,gasto=g,registro=registro))
        self.navegar.emit("impacto")
        if not registro:
            self.cargar_gantt_costos()

    def cargar_gantt_costos(self):
        self.solicitar.emit(dict(tipo="PLAN",accion="leer_costos",etapa=self.etapa))

    def recibir_gantt_costos(self,msg):
        if "error" in msg or (msg.get("alcance")=="costos" and msg.get("etapa")==self.etapa):
            self.gantt_costos.emit(msg)

    def invalidar_impacto(self):
        self.impactos.pop(self.etapa,None)

    def calcular_impacto(self,datos):
        self.invalidar_impacto()
        p,g=self.valores[self.etapa]
        x=dict(datos);origen=str(x.pop("origen","Manual"))[:200]
        try:
            r=impacto_costos.calcular(p,g,**x)
        except (ValueError,TypeError,KeyError) as error:
            self.error_impacto.emit(str(error));return
        texto=impacto_costos.texto(r,self.etapa,origen)
        self.impactos[self.etapa]=dict(datos=datos,resultado=r,texto=texto)
        self.resultado_impacto.emit(texto)

    def informe_impacto(self):
        registro=self.impactos.get(self.etapa)
        if not registro:return
        self.borrador.emit(f"Impacto económico · B{self.etapa}",registro["texto"])
        self.pestana.emit(0)
        self.nota.emit("Revisa los supuestos y guarda el informe para conservarlo en el servidor.")
        self.navegar.emit("informes")

    def resumen(self):
        p, g = self.valores[self.etapa]
        r = costos.indicadores(p,g)
        resumen = (f"B{self.etapa} · {self.saldo} · Sobrecosto real {costos.porcentaje(r['sobrecosto_pct'])}"
                   f" · Presupuesto {costos.clp(p)} · Gasto {costos.clp(g)}")
        escenario = self.escenarios.get(self.etapa)
        if escenario:
            resumen += "\n\n" + costos.texto_simulacion(escenario)
        impacto=self.impactos.get(self.etapa)
        if impacto:
            resumen += "\n\n" + impacto["texto"]
        return resumen

    def datos_analisis(self, ingreso=None, informe="", obra=""):
        return diagnostico.contexto(self.etapa,*self.valores[self.etapa],self.escenarios.get(self.etapa),ingreso,informe,obra)

    def contenido(self):
        return diagnostico.renderizar(self.datos_analisis())

    def abrir_analisis(self):
        if self.analisis_pendiente is not None:
            self.navegar.emit("analisis")
            return
        p,g=self.valores[self.etapa]
        self.contexto_analisis.emit(f"B{self.etapa} · Presupuesto {costos.clp(p)} · Gasto {costos.clp(g)}")
        self.navegar.emit("analisis")

    def analizar(self,informe,obra,ingreso,usar_ia):
        if self.analisis_pendiente is not None:return
        if len(informe)>6500 or len(obra)>1800:
            self.estado_analisis.emit("Máximo 6500 caracteres de informe y 1800 de contexto.",False);return
        datos=self.datos_analisis(None if ingreso==-1 else ingreso,informe,obra)
        if not usar_ia:
            self.mostrar_diagnostico(datos,None,"local","Diagnóstico local; no interpreta texto libre.")
            return
        self.numero_analisis+=1
        tarea=TrabajoAnalisis(self.numero_analisis,datos)
        self.analisis_pendiente=(self.numero_analisis,datos,tarea)
        tarea.senales.terminado.connect(self.fin_analisis)
        self.estado_analisis.emit("Analizando…",True)
        QThreadPool.globalInstance().start(tarea)

    def fin_analisis(self,numero,resultado,error):
        if self.analisis_pendiente is None or self.analisis_pendiente[0]!=numero:return
        _,datos,_=self.analisis_pendiente
        self.analisis_pendiente=None
        if datos!=self.datos_analisis(datos["ingreso"],datos["informe"],datos["contexto"]):
            self.estado_analisis.emit("La etapa o los valores cambiaron; genera un análisis nuevo.",False);return
        self.mostrar_diagnostico(datos,resultado,"ia" if resultado else "local",error or "Diagnóstico IA generado. Revisa las recomendaciones.")

    def mostrar_diagnostico(self,datos,resultado,origen,nota):
        self.borrador.emit(f"Diagnóstico de costos · B{datos['etapa']}",diagnostico.renderizar(datos,resultado,origen))
        self.pestana.emit(0)
        self.estado_analisis.emit(nota,False)
        self.nota.emit(nota)
        self.navegar.emit("informes")

    def preparar(self, texto, observacion):
        if not texto.strip():
            cuerpo = self.contenido()
            if observacion.strip():
                cuerpo = cuerpo.replace("\n\n## 2.", " · Observación declarada: "+diagnostico.limpio(observacion,220)+"\n\n## 2.",1)
            self.borrador.emit(f"Control de costos · B{self.etapa}", cuerpo)
            self.nota.emit("Revisa el borrador. Guardar conserva una copia del informe en el servidor.")
        else:
            self.nota.emit("Borrador existente conservado. Usa «Usar datos actuales del panel» para regenerarlo con la etapa y valores vigentes.")

    def reporte(self, cuerpo, destino):
        p, g = self.valores[self.etapa]
        return modelos.ReporteEconomico(self.id, cuerpo, f"B{self.etapa}", presupuesto=p, gasto=g,
                                        simulacion=self.escenarios.get(self.etapa))
