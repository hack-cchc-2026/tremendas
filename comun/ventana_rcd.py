from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QFormLayout, QLineEdit, QComboBox,
    QDialogButtonBox, QMessageBox, QAbstractItemView, QHeaderView)
from comun.rcd import FACTORES, CLASES, DESTINOS, APLICA, PERMISO


class PanelRCD(QDialog):
    solicitar = pyqtSignal(dict)

    def __init__(self, padre):
        super().__init__(padre)
        self.rol = padre.id[0]
        self.setWindowTitle("NexoObra | Gestión ambiental RCD")
        self.resize(1050, 650)
        self.filas = []
        self.config = {}
        layout = QVBoxLayout(self)
        titulo = QLabel("Gestión ambiental y trazabilidad de residuos")
        titulo.setStyleSheet("font-size:20px;font-weight:bold;color:#08776f")
        layout.addWidget(titulo)
        self.resumen = QLabel("Cargando registros…")
        self.resumen.setWordWrap(True)
        layout.addWidget(self.resumen)
        self.alertas = QLabel()
        self.alertas.setWordWrap(True)
        self.alertas.setStyleSheet("color:#783e07;background:#ffedce;padding:8px")
        layout.addWidget(self.alertas)
        self.tabla = QTableWidget()
        self.columnas = [("id","ID"),("fecha","Fecha"),("etapa","Etapa"),("material","Material"),
            ("clase","Clase"),("volumen","m³"),("masa_kg","kg medidos"),("destino","Destino"),("revision","Revisión")]
        if self.rol != "E":
            self.columnas += [("gestor","Gestor/destino"),("autorizacion","Autorización"),
                              ("comprobante","Comprobante"),("costo_clp","Costo CLP"),("justificacion","Motivo costo")]
        self.tabla.setColumnCount(len(self.columnas))
        self.tabla.setHorizontalHeaderLabels([v for _,v in self.columnas])
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.tabla)
        botones = QHBoxLayout()
        layout.addLayout(botones)
        acciones = [("Actualizar", lambda: self.enviar("listar"))]
        if self.rol == "A":
            acciones.append(("Configurar obra y normativa",self.configurar))
        if self.rol in "BDE":
            acciones.append(("Registrar residuo",self.registrar))
        if self.rol == "D":
            acciones.append(("Revisar lote / retiro",self.revisar))
        if self.rol == "C":
            acciones.append(("Registrar costo y motivo",self.costear))
        for nombre,funcion in acciones:
            boton = QPushButton(nombre)
            boton.clicked.connect(funcion)
            botones.addWidget(boton)
        nota = QLabel("Control interno documental · No certifica cumplimiento ni presenta declaraciones oficiales.")
        nota.setWordWrap(True)
        layout.addWidget(nota)

    def abrir(self):
        self.enviar("listar")
        self.show()
        self.raise_()

    def enviar(self, accion, **datos):
        self.solicitar.emit(dict(tipo="RCD", accion=accion, **datos))

    def recibir(self,msg):
        if "error" in msg:
            QMessageBox.warning(self,"Gestión RCD",msg["error"])
            return
        self.config = msg["config"]
        self.filas = msg["filas"]
        r = msg["resumen"]
        if r:
            estimado = "sin configurar" if r["estimado"] is None else f'{r["estimado"]:,.2f} m³'
            self.resumen.setText(f'Generación registrada: {r["volumen"]:,.2f} m³  |  Referencia obra: {estimado}  |  Valorización: {r["valorizado_m3"]:,.2f} m³\n'
                f'{r["anio"]} · No peligroso: {r["no_peligroso_t"]:,.3f} t | Peligroso: {r["peligroso_kg"]:,.2f} kg | Tóxico agudo: {r["toxico_kg"]:,.2f} kg\n'
                f'Pendientes de revisión: {r["pendientes"]} | Costo registrado: $ {r["costo_clp"]:,.0f} CLP')
            self.alertas.setText("\n".join(r["alertas"]) or "Sin alertas detectadas en los datos registrados. No equivale a cumplimiento acreditado.")
        else:
            self.resumen.setText("Mis reportes de residuos y estado de revisión")
            self.alertas.setText("Separa e informa residuos sospechosos al encargado de prevención; no los manipules sin autorización.")
        self.tabla.setRowCount(len(self.filas))
        for i,fila in enumerate(self.filas):
            for j,(clave,_) in enumerate(self.columnas):
                valor = fila.get(clave)
                self.tabla.setItem(i,j,QTableWidgetItem("Pendiente" if valor is None else str(valor)))

    def formulario(self,titulo,campos,inicial=None):
        inicial = inicial or {}
        d = QDialog(self)
        d.setWindowTitle(titulo)
        d.resize(560,350)
        f = QFormLayout(d)
        controles = {}
        for clave,etiqueta,opciones in campos:
            if opciones:
                w = QComboBox()
                w.addItems(list(opciones))
                if clave in inicial:
                    w.setCurrentText(str(inicial[clave]))
            else:
                valor = inicial.get(clave)
                w = QLineEdit("" if valor is None else str(valor))
            f.addRow(etiqueta,w)
            controles[clave] = w
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        botones.accepted.connect(d.accept)
        botones.rejected.connect(d.reject)
        f.addRow(botones)
        if d.exec() != QDialog.DialogCode.Accepted:
            return None
        datos = {k:w.currentText() if isinstance(w,QComboBox) else w.text().strip() for k,w in controles.items()}
        try:
            for clave in ("superficie","volumen","masa_kg","costo_clp"):
                if clave in datos:
                    datos[clave] = float(datos[clave].replace(",",".")) if datos[clave] else None
        except ValueError:
            QMessageBox.warning(self,"Datos inválidos","Introduce cantidades numéricas, sin separador de miles.")
            return None
        return datos

    def configurar(self):
        datos = self.formulario("Datos de la obra",[
            ("comuna","Comuna",None),("tipo_edificacion","Tipo de edificación",FACTORES),
            ("superficie","Superficie total (m²)",None),("aplica","NCh 3562 según contrato/RCA",APLICA),
            ("plan","Plan RCD: referencia y responsable",None),("municipal","Permiso municipal aplicable",PERMISO),
            ("permiso","Ordenanza / permiso y vigencia",None)],
            dict(self.config, tipo_edificacion=self.config.get("tipo", "")))
        if datos is not None:
            self.enviar("configurar",**datos)

    def registrar(self):
        campos = [("etapa","Etapa (B1, B2…)",None)] if self.rol != "B" else []
        datos = self.formulario("Nuevo lote de residuos",campos+[
            ("material","Material / descripción",None),("clase","Clasificación preliminar",CLASES),
            ("volumen","Volumen (m³)",None),("masa_kg","Masa medida (kg) · opcional",None)],{"clase":"Por clasificar"})
        if datos is not None:
            self.enviar("registrar",**datos)

    def seleccionado(self):
        i = self.tabla.currentRow()
        if i < 0:
            QMessageBox.information(self,"Seleccionar lote","Selecciona un registro de la tabla.")
            return None
        return self.filas[i]

    def revisar(self):
        fila = self.seleccionado()
        if fila is None:
            return
        datos = self.formulario("Revisión documental por prevención",[
            ("clase","Clasificación revisada",CLASES),("masa_kg","Masa medida (kg)",None),
            ("destino","Estado / destino",DESTINOS),("gestor","Gestor y sitio (si externo)",None),
            ("autorizacion","Autorización / vigencia (si externo)",None),
            ("comprobante","Folio recepción / retiro (si externo)",None)],fila)
        if datos is not None:
            self.enviar("revisar",id=fila["id"],**datos)

    def costear(self):
        fila = self.seleccionado()
        if fila is None:
            return
        datos = self.formulario("Costo de gestión del lote",[
            ("costo_clp","Costo total real (CLP)",None),("justificacion","Motivo / factura / servicio",None)],fila)
        if datos is not None:
            self.enviar("costear",id=fila["id"],**datos)
