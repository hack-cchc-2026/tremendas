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
