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


## NexoObra · Gestión ambiental (RCD)

Desde cualquier ventana conectada, abrir **Gestión ambiental · RCD**. La información se conserva
en SQLite en el servidor (una obra activa, como la planificación actual); actualizar para ver cambios.

- A (dirección): configura comuna, superficie y tipo de edificación, aplicabilidad NCh 3562,
  referencia al plan y permisos municipales; visualiza volumen, masa anual, valorización y costos.
- B (planificación): registra los lotes de su etapa, y consulta el avance ambiental compartido.
- C (costos): registra costos reales de gestión por lote y su justificación documental.
- D (prevención): registra y revisa clasificación, masa y destino. El retiro externo requiere
  gestor/sitio, referencia de autorización y comprobante de recepción. Se trata de control
  documental manual; no verifica autenticidad ni autoriza transporte.
- E (terreno): informa residuos y revisa el estado de sus propios reportes.

**Reglas del prototipo:** referencia de generación = superficie × 0,26 m³/m² (altura)
o × 0,21 m³/m² (extensión); no es un límite legal. Las alertas anuales usan masas medidas,
sin convertir volúmenes a toneladas automáticamente. Clasificación pendiente o masa ausente
dejan la evaluación incompleta. DS 1 art. 25: más de 12 t/año sujetas a su régimen (declaración
anual al 30 de marzo siguiente); DS 148 art. 25: más de 12 kg/año tóxicos agudos o más de
12 t/año de otros residuos peligrosos (plan ante autoridad sanitaria). Confirmar obligaciones
por establecimiento, permisos, contrato/RCA y reglas específicas con el responsable.
El formulario no constituye un plan completo ni emite declaraciones a RETC/SINADER o SIDREP.
Registrar un lote una sola vez; la revisión actualiza ese lote, evitando duplicar volumen.
El sistema no sustituye segregación, controles de transporte y comprobación oficial de destinos.

Fuentes: [Ley 20.879](https://www.bcn.cl/leychile/navegar?idNorma=1084262),
[DS 148/2003](https://www.bcn.cl/leychile/navegar?idNorma=226458),
[DS 1/2013](https://www.bcn.cl/leychile/navegar?idNorma=1050536),
[NCh 3562, referencia MOP](https://aeropuertos.mop.gob.cl/uploads/sites/10/2025/01/Anexo-N%C2%B01-ETG-45-Plan-de-Gestion-de-Residuos-en-Obra.pdf),
[estudio CChC 2020](https://catalogo.extension.cchc.cl/documentos/documentos/45117-2.pdf).
Los permisos de la municipalidad deben confirmarse según comuna.

Pruebas del backend: `python -m unittest discover -s tests -v`.


## NexoObra · Diseño de escritorio del agente A

El panel del administrador general cambia exclusivamente su presentación visual
(`agentes/agente_a/frontend/ventana.py` y el logotipo local). Ejecutar el servidor
habitual y abrir `python agentes/lanzar.py A`.

- Identidad NexoObra, menú lateral, tarjetas de últimos informes de avance,
  costos y seguridad, formulario de directivas y registro de sesión.
- Los controles existentes (Carta Gantt, gestión RCD, destinatario y enviar
  directiva) conservan exactamente sus señales y funciones originales.
- **Elementos nuevos exclusivamente visuales:** logotipo, encabezado de perfil,
  indicador «Resumen» del menú (etiqueta pasiva, no botón), títulos y contenedores
  de tarjetas. No ejecutan acciones ni representan datos nuevos. «Sin informes»
  se mantiene hasta recibir los reportes reales.
- No se modifica el backend, API, protocolo, base de datos ni otras ventanas.
  El nuevo diseño no incorpora métricas, filtros ni funciones simuladas.
