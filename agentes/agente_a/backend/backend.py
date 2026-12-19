from PyQt6.QtCore import pyqtSignal
from comun import modelos
from comun.riesgos_dotacion import Dotacion, evaluar as evaluar_dotacion
from comun.backend import Backend


class BackendA(Backend):
    riesgos_actualizados = pyqtSignal(list)
    borrador_riesgo = pyqtSignal(str,str)
    perfil = pyqtSignal(str)
    informe = pyqtSignal(str, str)
    detalle_informe = pyqtSignal(str, str)
    obras = pyqtSignal(list, int)
    reiniciar = pyqtSignal()
    gantt = pyqtSignal(str, list, int)
    estado = pyqtSignal(str)
    listo = pyqtSignal(bool)
    confirmar_archivo = pyqtSignal()

    def __init__(self, ident):
        super().__init__(ident)
        self.obra = 1
        self.dotaciones = {}
        self.carta = modelos.CartaGantt.desde_datos([])
        self.informes_recibidos = {}
        self.registro_sesion = []

    def identificar(self, nombre):
        self.nombre_usuario = nombre.strip()
        self.perfil.emit(self.nombre_usuario)

    def guardar_registro(self, texto):
        # Se conserva en el backend local de A; no se muestra como una ventana.
        self.registro_sesion.append(texto)
        self.registro_sesion = self.registro_sesion[-200:]

    def abrir_vista(self, nombre):
        permitidas = {"panel", "planificacion", "ambiental", "area_plan",
                      "costos", "prevencion", "trabajadores", "riesgos", "directiva"}
        if nombre not in permitidas:
            return
        if nombre == "planificacion":
            self.abrir_plan()
        else:
            self.navegar.emit(nombre)

    def resumen(self):
        return "Directiva"

    def reporte(self, cuerpo, destino):
        return modelos.Directiva(self.id, cuerpo, destinatario=destino)

    def mensaje(self, msg):
        super().mensaje(msg)
        origen = msg["origen"]
        datos=msg.get("datos",{})
        if origen.startswith("B") and isinstance(datos,dict) and datos.get("tipo")=="riesgo_dotacion":
            obra=msg.get("obra")
            if type(obra) is not int:
                return
            try:
                d=Dotacion.desde_datos(datos)
            except (ValueError,KeyError,TypeError):
                self.aviso.emit("Reporte de dotación inválido.")
                return
            self.dotaciones[(obra,origen)]=(d,msg["hora"])
            if obra==self.obra:self.publicar_riesgos()
            return
        if msg.get("obra", 1) == self.obra and origen[0] in "BCD":
            texto = origen + " · " + msg["cuerpo"]
            self.informes_recibidos[origen] = dict(msg)
            self.informe.emit(origen[0], texto[:100])
            self.detalle_informe.emit(origen[0], texto)

    def riesgos_obra(self):
        filas=[]
        actividades=self.carta.actividades
        for i,a in enumerate(actividades):
            registro=self.dotaciones.get((self.obra,a.responsable))
            if registro is None:continue
            d,hora=registro
            r=evaluar_dotacion(d,a.avance,a.atraso_dias)
            r.update(etapa=a.responsable,nombre=a.nombre,hora=hora,
                     siguientes=[x.responsable+" · "+x.nombre for x in actividades[i+1:]])
            filas.append(r)
        orden={"CRÍTICO":0,"ALTO":1,"REVISAR":2,"CONTROLADO":3,"CERRADO":4}
        return sorted(filas,key=lambda r:orden[r["nivel"]])

    def publicar_riesgos(self):
        self.riesgos_actualizados.emit(self.riesgos_obra())

    def preparar_riesgo(self, etapa):
        r=next((r for r in self.riesgos_obra() if r["etapa"]==etapa),None)
        if r is None or r["nivel"] not in ("CRÍTICO","ALTO","REVISAR"):
            return
        if etapa not in self.destinos:
            self.aviso.emit("El responsable de esta etapa no está conectado.")
            return
        objetivo = (f"proponer recuperación de la brecha de {r['brecha']} trabajadores"
                    if r["brecha"] else "investigar la causa de la detención")
        texto=(f"{r['nombre']}: confirmar disponibilidad y especialidades, {objetivo} "
               "y validar con Prevención y Costos. Informar plazo revisado antes de ejecutar cambios.")
        self.borrador_riesgo.emit(etapa,texto)
        self.navegar.emit("directiva")

    def seleccionar(self, obra):
        self.solicitar.emit(dict(tipo="PLAN", obra=obra))

    def crear_obra(self, nombre):
        self.solicitar.emit(dict(tipo="PLAN", accion="crear_obra", nombre=nombre))

    def abrir_plan(self):
        self.estado.emit("")
        self.navegar.emit("planificacion")
        self.seleccionar(self.obra)

    def cambiar(self, accion, nombre, etapa):
        if accion == "renombrar" and not etapa:
            self.estado.emit("Selecciona una actividad.")
        elif accion == "archivar":
            self.confirmar_archivo.emit()
        else:
            self.solicitar.emit(dict(tipo="PLAN", obra=self.obra, accion=accion, nombre=nombre, id=etapa))

    def archivar(self, confirmado):
        if confirmado:
            self.solicitar.emit(dict(tipo="PLAN", obra=self.obra, accion="archivar"))

    def recibir_plan(self, msg):
        if "error" in msg:
            self.estado.emit(msg["error"])
            self.aviso.emit(msg["error"])
            return
        if self.obra != msg["obra"]:
            self.reiniciar.emit()
            self.estado.emit("")
        self.obra = msg["obra"]
        self.obras.emit(msg["obras"], self.obra)
        self.listo.emit(True)
        self.carta = modelos.CartaGantt.desde_datos(msg["actividades"])
        filas = []
        total = 0
        for a, inicio, dias in self.carta.tramos():
            total += dias + a.atraso_dias
            rango = f"{inicio}–{inicio + dias - 1}" + ("" if a.duracion_estimada_dias else "*")
            columnas = [a.responsable, a.nombre, rango, f"{a.avance:.1f} %"]
            filas.append((columnas, f"{a.estado} · {a.atraso_dias} días de atraso",
                          inicio, dias, a.avance, a.atraso_dias))
        titulo = f"Carta Gantt · {len(filas)} etapas · Día 1 a {total}" if filas else "Sin etapas activas"
        self.gantt.emit(titulo, filas, total)
        self.publicar_riesgos()
        if msg["accion"] != "leer":
            self.estado.emit("Plan actualizado. Al reactivar se conserva la actividad original.")

