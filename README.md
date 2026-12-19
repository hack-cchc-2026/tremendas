# Tremendas

Repositorio del equipo **Tremendas** en el Hack 2026 CChC (18 al 20 de diciembre de 2026).

**Track:** Agentes para la obra


construccion/
├── README.md
├── comun/                      # Código compartido por servidor y agentes
│   ├── protocolo.py            # Sobre del mensaje y (de)serialización
│   ├── tipos.py                # Tipos de mensaje y estados de etapa
│   └── parametros.py           # Host, puerto y constantes compartidas
│
├── servidor/                   # Bus de mensajes central
│   ├── main.py                 # Punto de entrada del servidor
│   ├── bus.py                  # Recibe, valida y enruta mensajes
│   ├── permisos.py             # Matriz de quién puede escribirle a quién
│   ├── registro.py             # Agentes conectados (A, B_n, C, D, E)
│   ├── almacen.py              # Estado de proyectos, etapas, costos e incidentes
│   ├── parametros.py
│   └── logs/                   # Log de todos los mensajes
│
└── agentes/
    ├── agente_a/               # A: CEO (único)
    │   ├── backend/
    │   │   ├── main.py
    │   │   ├── logica.py       # Pide resúmenes y emite directivas
    │   │   └── cliente.py      # Conexión al servidor
    │   └── frontend/
    │       ├── main.py
    │       └── ventana.py      # Panel global: avance, costos, accidentes
    │
    ├── agente_b/               # B_n: encargados de proceso (múltiples)
    │   ├── backend/
    │   │   ├── main.py         # Recibe --etapa N --nombre "andamios"
    │   │   ├── logica.py       # Estado propio, atrasos, aviso a B_(n-1) y B_(n+1)
    │   │   └── cliente.py
    │   └── frontend/
    │       ├── main.py
    │       └── ventana.py      # Avance de la etapa y estado de la etapa anterior
    │
    ├── agente_c/               # C: economía (único)
    │   ├── backend/
    │   │   ├── main.py
    │   │   ├── logica.py       # Presupuesto por etapa y detección de excesos
    │   │   └── cliente.py
    │   └── frontend/
    │       ├── main.py
    │       └── ventana.py      # Gastos por etapa y alertas económicas
    │
    ├── agente_d/               # D: accidentes laborales (único)
    │   ├── backend/
    │   │   ├── main.py
    │   │   ├── logica.py       # Clasifica incidentes y estima su costo
    │   │   └── cliente.py
    │   └── frontend/
    │       ├── main.py
    │       └── ventana.py      # Incidentes por etapa y por obrero
    │
    └── agente_e/               # E: obreros (múltiples)
        ├── backend/
        │   ├── main.py         # Recibe --id obrero
        │   ├── logica.py       # Reporta incidentes a D
        │   └── cliente.py
        └── frontend/
            ├── main.py
            └── ventana.py      # Formulario simple de reporte


## NexoObra · Dirección de obra (agente A)

La interfaz PyQt6 utiliza una ventana contenedora `VentanaA` y un objeto
`QWidget` independiente por página, organizado en `frontend/ventanas/`.
El estilo se concentra en `frontend/estilo.py` y el logo en `frontend/`.

```text
agentes/agente_a/
├── main.py                 # Conexiones de señales entre capas y transporte
├── backend/
│   └── backend.py          # Datos, validación, permisos, planes e informes
└── frontend/
    ├── ventana.py          # Cabecera, navegación y QStackedWidget
    ├── estilo.py
    ├── nexoobra-horizontal.png
    └── ventanas/
        ├── resumen.py      # Gantt resumida y tarjetas B/C/D
        ├── planificacion.py # Editor Gantt existente (conservado)
        ├── area.py         # Planificación, costos, prevención y vistas pendientes
        └── directiva.py    # Formulario para enviar directivas
```

**Flujo:** la interfaz emite intenciones (`solicitar_vista`, `enviar`,
`cambio`, `confirmado`); el backend valida y emite señales de navegación,
datos y avisos. `main.py` conecta todas las capas; ninguna página accede al
cliente ni al servidor. El backend conserva la carta Gantt y el último
mensaje por identificador emisor en memoria; las tarjetas muestran el último
informe por área (no son indicadores agregados ni inventados). La actividad
de sesión se conserva internamente, sin panel visible.

- **Gestión ambiental · RCD:** entrada visual pendiente de integrar con la
  rama ambiental; no consulta ni modifica datos.
- **Trabajadores:** entrada visual sin datos disponibles en el protocolo
  actual de A; no concede permisos nuevos.
- **Perfil:** muestra el rol y el identificador del agente, no una identidad
  personal autenticada.
- **Directivas:** usa los destinatarios permitidos y las validaciones existentes.
- La carta Gantt muestra días relativos, avance y atrasos según el backend.

No se altera el protocolo, el servidor ni el código de los demás agentes.

Prueba focalizada: `QT_QPA_PLATFORM=offscreen python pruebas/test_agente_a.py`.

## Actualización de identidad visual y demostración

Sobre main `497a65e` (selección de obras, supervisión e inicio de sesión actualizado), se conserva la autenticación existente y
los agentes F y 0, así como la selección de obras. La demo local inicia el servidor real y ofrece cinco áreas
principales sin prefijos técnicos, con submenús de planificación y trabajadores.
F y 0 están disponibles como accesos secundarios independientes. Los identificadores
del protocolo no cambian; las cuentas ficticias solo se crean en una base demo nueva.

- Selector y agente A: modo oscuro, Poppins incluida con licencia OFL,
  iconografía vectorial, azul luminoso y turquesa. El resumen pone los informes
  a la derecha de la carta Gantt y mantiene los colores de atrasos.
- El nombre de usuario autenticado llega a A desde el punto de entrada y se
  presenta mediante una señal del backend A. El protocolo actual no entrega
  el nombre personal completo; se usa el usuario validado, no una identidad inventada.
- B, C, D, E, F, 0 y el nuevo inicio de sesión conservan su código/estética de main. Las vistas ambientales
  y trabajadores de A siguen pendientes de datos e integración; la rama ambiental
  anterior no se fusiona automáticamente.
- Demo Windows: extraer todos los archivos y ejecutar `Abrir_NexoObra.bat`.
  Se requiere Python 3.10+ e Internet para instalar PyQt6 por primera vez.
  Las cuentas demo son ficticias y no se deben utilizar en producción.
- Pruebas: `python demo.py --prueba`, `python pruebas/test_agente_a.py`,
  `python pruebas/acceso.py`, `python pruebas/integracion_agentes.py`.

### Riesgos operacionales por falta de dotación

- En Planificación (B), abre **Riesgos de dotación**, confirma la jornada,
  registra la dotación requerida, el mínimo operativo validado por el responsable,
  los trabajadores disponibles y si existe una detención efectiva.
- El motor determinista de `comun/riesgos_dotacion.py` calcula la brecha de
  personal, clasifica el riesgo y propone responsables y acciones. No usa IA
  generativa, no calcula días de atraso inventados ni autoriza el reinicio.
- El responsable puede reportar explícitamente a Dirección (A) usando el
  protocolo actual; la obra se asigna en el servidor por etapa. Dirección
  muestra alertas y un plan de recuperación. Una directiva se prepara como
  borrador y solo se envía si el usuario lo confirma en el formulario existente.
- La lista de etapas posteriores procede de la Gantt; sus dependencias se deben
  verificar, no se asumen automáticamente. La seguridad y la disponibilidad de
  las cuadrillas, costos, especialidades y restricciones deben validarse.
- La asistencia E aún no se transmite a esta evaluación: no hay detección
  automática por presencia ni datos inventados. La vista de Dirección usa los
  últimos reportes recibidos por obra y etapa durante la sesión. El servidor
  conserva los mensajes/objetos según el protocolo existente, pero la vista
  todavía no recarga el histórico al reiniciar. No se cambian permisos ni servidor.
- Prueba: `python pruebas/riesgos_dotacion.py`.

### Reprogramación de la Gantt por dotación (A y B)

1. En B > Riesgos de dotación, el responsable puede informar el **atraso total previsto** de su etapa en días, incluyendo los días de atraso real ya registrados. «Sin estimación confirmada» deja el riesgo visible, sin proponer fechas inventadas.
2. En A > Riesgos operacionales > Simular reprogramación (o Carta Gantt > Reprogramación de la Gantt), el motor compara los rangos vigentes y propuestos, calcula el desplazamiento de cada etapa posterior y el cambio en la fecha relativa de término.
3. Dirección revisa el impacto y aprueba explícitamente. El servidor recalcula dentro de una transacción, verifica la huella del cronograma vigente y almacena el pronóstico aprobado y el historial de revisiones en SQLite (`reprogramaciones`). B recibe el pronóstico actualizado para su etapa y el resumen del supervisor 0 refleja el mismo calendario.
4. Un nuevo reporte confirmado puede reducir el pronóstico si se recupera la dotación. Nunca reduce el atraso real registrado. Se usa `max(atraso real, atraso programado)`, sin acumular dos veces el mismo retraso. Guardar metas y avance desde B no sobrescribe el pronóstico.

**Límites:** se conserva el modelo secuencial de etapas existente, con días relativos (no calendario laboral ni dependencias CPM). No se desplazan etapas posteriores ya iniciadas ni se aprueban cronogramas con duraciones sin estimar. La previsión depende del plazo reportado por el responsable, no de una fórmula de productividad ni de IA. No se asignan trabajadores, no se reinicia la obra ni se envían directivas de forma automática. Los reportes de dotación siguen siendo manuales y las propuestas viven en la sesión de A; las revisiones aprobadas sí persisten. El servidor migra la base existente sin eliminar datos.

Prueba: `python pruebas/reprogramacion_gantt.py` (motor, socket B→A, permisos, vista previa, aprobación, persistencia, conflicto de versión, recuperación y aislamiento por obra).


### Plan diario inteligente (Agente B)

Reinicia el servidor y abre B → **Plan diario IA**. Selecciona una fecha y
carga la jornada. Agrega identificadores E del personal de la etapa, oficios
validados y estado. Una persona sin confirmación se mantiene Pendiente y no
se asigna. Importa metas pendientes de la Gantt como borrador o agrega tareas
por bloque AM/PM, prioridad 1–3, dotación mínima/objetivo y frente liberado.
Completa el oficio y valida las restricciones antes de marcar Sí. Guarda para
generar la propuesta del día: prioridad alta primero, cobertura de mínimos
seguida de refuerzo a objetivos. No se considera apto al personal de otro
oficio, no se duplica una persona en el mismo bloque y se bloquean tareas
sin frente liberado o sin mínimo. El algoritmo es una heurística, no una
garantía matemática de plazo óptimo ni una autorización de ejecución.

La marcación de entrada/salida de E autenticado se guarda en el servidor.
Si el trabajador figura en la jornada de hoy (fecha de Santiago), el servidor
actualiza la disponibilidad y envía la nueva propuesta a B sin recargar.
Un trabajador ausente sin marcación debe ser confirmado por B: edita el estado
a Ausente y guarda. Las jornadas se conservan por fecha y etapa; una versión
antigua no puede sobrescribir una marcación nueva. Las tareas y la dotación
de otra fecha requieren preparación explícita; no se presume que un plan
previo se repite. Las propuestas recalculan el día, no registran ejecución
histórica de cada bloque ni cambian automáticamente la Gantt. Validar
precedencias, competencias, permisos y descansos con Prevención; informar
eventuales atrasos a Dirección y costos con los flujos existentes.

La opción de IA solicita recomendaciones a OpenAI Responses API con
`OPENAI_API_KEY` y `OPENAI_MODEL` del entorno del agente B, igual que
el módulo de Costos. Envía solo cantidades de personal y tareas numeradas,
sin nombres ni identificadores. No guarda la clave y la planificación local
sigue operativa ante falta de conexión, credencial o respuesta del proveedor.
Pruebas sin Qt ni API externa: `python -m pruebas.plan_diario`.


### Control de costos y simulación de medidas (C)

- En Control de costos se registra el presupuesto y el gasto acumulado por etapa (CLP). Se muestra el consumo del presupuesto y el **sobrecosto real (%)**: `max(gasto - presupuesto, 0) / presupuesto * 100`. Sin presupuesto positivo el porcentaje no es calculable. Gastar menos que el presupuesto no implica ahorro final.
- En «Simular medidas de control de costos» se informa el gasto futuro pendiente sin intervención, se elige la medida (refuerzo, redistribución, reprogramación, optimización de compras u otra) y se ingresan su costo y ahorro futuro bruto estimado. El escenario compara `gasto + pendiente` frente a `gasto + pendiente + costo - ahorro`; el ahorro neto es ahorro bruto menos costo. Los porcentajes de sobrecosto usan el mismo presupuesto; la diferencia se expresa en puntos porcentuales.
- La simulación nunca altera el gasto real, aprueba compras ni autoriza una medida. Requiere supuestos manuales y válidos (el ahorro no puede superar el gasto pendiente). Se conserva un escenario calculado por etapa en la sesión y se invalida si cambian montos o supuestos. Los importes individuales conservan el rango de los controles existentes (0–2.147.483.647 CLP).
- «Crear informe con la simulación» genera un borrador revisable con montos, porcentajes, fórmulas y acción propuesta. «Guardar informe» conserva la copia en SQLite mediante el sistema existente; «Enviar informe» del panel remite el escenario vigente y los indicadores a Dirección (A) o a un destinatario permitido. Los valores y escenarios de C no se recargan automáticamente desde el historial al reiniciar. No se modifica el protocolo ni el servidor.
- Prueba de cálculo e integración: `python pruebas/simulacion_costos.py`. Incluye sobrecosto real, presupuesto cero, medida favorable y desfavorable, supuestos inválidos, aislamiento, invalidación, guardado de informe y envío a A.

### Diagnóstico predictivo de costos (informes C)

En **Informes > Diagnóstico predictivo · texto libre e IA** se puede pegar un informe, contexto opcional y el ingreso total de venta (CLP, misma base de IVA e impuestos que los costos). El panel y la simulación vigente aportan los valores financieros confirmados; el presupuesto de costos no se confunde con ingresos. El motor calcula sobrecosto real/proyectado, ahorro neto, utilidad y margen (utilidad/venta × 100), sin permitir que la IA modifique estas cifras. Sin costo final o ingreso confirmado, marca la información faltante en vez de inventar datos. El borrador respeta las cinco secciones Markdown de diagnóstico, partidas, ganancia, plan priorizado y metodología; se puede revisar en «Vista previa Markdown» y guardar en el historial existente.

- **Diagnóstico local:** funciona sin API; utiliza umbrales orientativos de 0/10/20% y una puntuación preventiva marcada [SUPUESTO] donde faltan datos. No interpreta texto libre, ni mide precios de mercado ni predice estadísticamente. La confianza indicada es un indicador conservador de cobertura de cuatro datos básicos (máximo 48%), no una probabilidad de acierto.
- **Analizar con IA:** integra Responses API, instrucción especializada en 80/20, partidas, desviaciones, seguridad y acciones. Se valida un esquema JSON estricto de las seis áreas y se renderiza localmente en Markdown. No hay cotizaciones en tiempo real ni cálculo automático de ahorros desde texto libre. Verificar las recomendaciones y no comprometer recursos sin validación.
- Para habilitar la IA, configura `OPENAI_API_KEY` como variable de entorno en tu computador antes de arrancar NexoObra. Puedes ajustar `OPENAI_MODEL` (predeterminado `gpt-5-mini`, sujeto a acceso). No introduzcas la clave en informes ni en GitHub. Se requiere conexión a Internet y el uso de la API puede generar costos. Antes de enviar el texto se solicita consentimiento; el adaptador pide `store: false` y no registra la clave. El servicio remoto puede aplicar sus políticas de tratamiento de datos. Si falla la llamada, se genera el informe local etiquetado, sin simular una respuesta de IA.
- `python pruebas/diagnostico_costos.py` valida la estructura, cifras, reglas, el adaptador con respuesta simulada y el flujo de PyQt6. No requiere API real. No se modifica servidor, permisos ni Gantt.


### Impacto económico de atrasos y desperdicios — Agente C

En **Control de costos**, selecciona una etapa, ingresa su presupuesto y gasto
acumulado, y abre **Analizar atrasos y desperdicios**. La opción Actualizar días
desde Gantt consulta la planificación en modo lectura (etapa activa, obra,
avance, atraso real y atraso adicional programado). La consulta no modifica
el plazo aprobado. Los días pueden corregirse manualmente con respaldo.

Ingresa los costos incrementales por día, el costo normal pendiente de la etapa
(sin las pérdidas futuras), y hasta cuatro materiales con cantidad desperdiciada
real y prevista, unidad y precio. Introduce los porcentajes de reducción
esperados y el costo de ejecutar las medidas para ver el ahorro neto y la
proyección con y sin intervención. El informe resultante puede guardarse por
el flujo de informes existente.

Las pérdidas históricas son parte del gasto acumulado: no se duplican en el
costo final. La proyección suma el gasto acumulado, el pendiente normal y
las pérdidas adicionales futuras. El ahorro estima exclusivamente pérdidas
futuras que se podrían evitar, menos el costo de la medida. Evita considerar
dos veces conceptos coincidentes; valida los supuestos con Planificación,
Compras y Prevención. Los importes son CLP, no tarifas de mercado consultadas.
No se recortan controles de seguridad/calidad para producir ahorros.

Prueba reproducible sin Qt ni API externa: `python -m pruebas.impacto_costos`.



### Demo de cuatro obras

Abrir `Abrir_NexoObra.bat` (o `python demo.py`). La nueva base local `datos_demo/nexoobra_cuatro_obras_demo.db` se inicializa una sola vez y conserva cambios; la base demo anterior no se reemplaza. Selecciona una obra desde Dirección o Supervisión. En Planificación selecciona obra y etapa.

| Obra ficticia | Avance medio inicial | Escenario |
|---|---:|---|
| Edificio Los Alerces | 5% | Obras preliminares en ejecución |
| Condominio Parque Norte | 25% | Fundaciones en curso, 4 días de atraso |
| Centro Logístico Cordillera | 75% | Instalaciones en curso, 3 días de atraso |
| Centro Comunitario La Plaza | 100% | Obra finalizada, 2 días de atraso histórico |

El avance es el promedio simple de las cinco etapas, no una ponderación financiera. El cronograma es relativo y los datos son ficticios. Los costos, incidentes y dotación no se precargan como indicadores reales. Las evaluaciones de seguridad ficticias se marcan como Demo. Las cuentas demo B1 a B20 corresponden a etapas distintas; cada obra dispone de cinco etapas. Este cambio no modifica las bases reales ni las reglas de autorización. 

Prueba de datos: `python pruebas/demo_escenarios.py`.

### Identidad visual común

Todos los agentes usan Poppins y la paleta oscura de Dirección (`comun/tema_nexoobra.py`). La leyenda compartida de Gantt identifica turquesa = avance ejecutado, verde azulado = trabajo pendiente y naranja = días adicionales de atraso real o previsto (el mayor de ambos). La suma de estos días extiende la secuencia programada; no equivale a una medición de ruta crítica.

### Interfaz unificada y actualización de integración

El acceso normal y el lanzador de demostración muestran el nombre de usuario
autenticado y su cargo en la cabecera de cada agente. A, B, C, D, 0 y F
utilizan navegación lateral de escritorio; E conserva la interfaz móvil.
La asistencia de E espera la conexión autenticada y confirma cada entrada o
salida con el servidor antes de abrir el registro. La consulta de estado no
equivale a una marcación. El formulario de reportes y de voz de E sigue siendo
una demostración local, no un envío de incidentes.

Verificación local: `python -m pruebas.integracion_agentes`,
`python -m pruebas.menu_lateral`, `python -m pruebas.perfil_usuario`,
`python demo.py --prueba`. Las pruebas de IA son simuladas; se requiere
configuración de la API real para validar el proveedor. La gestión ambiental
continúa pendiente de integración y revisión.

### Prevención en Dirección

En la pestaña **Prevención**, Dirección consulta las últimas 200 evaluaciones
de seguridad remitidas por D a A, correspondientes a la obra seleccionada.
Puede filtrar por etapa y gravedad, ver los totales de la selección y el mayor
costo estimado individual (no una suma de pérdidas), y preparar una directiva
para solicitar medidas, responsables y plazos a D si está conectado.
La consulta no modifica reportes y omite datos personales de la tabla.
El último informe de la sesión se muestra por separado. El número de
evaluaciones no representa accidentes únicos ni casos cerrados; la ausencia
de evaluaciones no demuestra seguridad. Las bases demo nuevas incluyen
ejemplos ficticios etiquetados; las bases existentes no se alteran.

Pruebas: `python -m pruebas.prevencion`, `python -m pruebas.integracion_agentes`.
