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

## NexoObra — demostración web

Esta rama incorpora el prototipo web en [nexoobra-frontend/](nexoobra-frontend/README.md) junto con el servidor TCP y las ventanas Python del equipo.

- **Web:** `cd nexoobra-frontend` y `node backend/server.cjs` (Node.js 20.6+, recomendado 22+). Abrir http://127.0.0.1:8000.
- **Escritorio:** desde la raíz, instalar PyQt6 en un entorno virtual (`python -m pip install PyQt6`), iniciar `python servidor/main.py` y, en terminales separadas, `python agentes/lanzar.py A`, `python agentes/lanzar.py D`, `python agentes/lanzar.py E1` (también B1, B2 y C).
- **Pruebas web:** desde la raíz, `node --test nexoobra-frontend/tests/*.test.cjs`.
- **Pruebas del bus:** desde la raíz, `python nexoobra-frontend/tests/test_bus.py`.

Los dos sistemas pueden ejecutarse en paralelo, pero todavía no sincronizan sus datos entre sí. Ver [contrato de integración](nexoobra-frontend/INTEGRATION.md). Usar exclusivamente datos ficticios y guardar la clave OpenAI en `nexoobra-frontend/backend/.env` local (nunca en Git). La autenticación y los permisos de producción aún no están implementados.
