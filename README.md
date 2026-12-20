# EcoFaena · Tremendas | Hack 2026 CChC

**Del hallazgo en terreno a la corrección documentada.** EcoFaena es una aplicación de escritorio para que trabajadores, capataces, prevencionistas y encargados de medio ambiente compartan el seguimiento ambiental de una obra.

[Instalación](#instalación-en-windows) · [Demo paso a paso](#demo-paso-a-paso) · [Cómo funciona la IA](#cómo-funciona-la-ia) · [Pruebas](#pruebas)

## El problema que abordamos

Un camión llega a retirar escombros. Desde el patio de carga, una trabajadora ve material expuesto. ¿Qué debe revisar antes de avisar al encargado? ¿Cómo sabrá el equipo de oficina si se corrigió la situación? ¿Dónde quedará la evidencia cuando toque preparar el informe mensual?

En una obra pequeña, esas preguntas suelen recaer en el prevencionista, que además atiende riesgos laborales. En proyectos con equipos ambientales, la dificultad está en conectar cada foto, guía de despacho o comprobante con la obligación, el plazo y la persona responsable. Si los registros quedan dispersos, reconstruir lo ocurrido semanas después consume tiempo y deja vacíos.

EcoFaena acerca las indicaciones al lugar donde se toma la decisión. Cada hallazgo puede conservar la imagen original, las observaciones, la acción solicitada, una foto posterior y la validación de oficina.

## Dos ventanas, una obra

Al abrir la aplicación aparecen dos ventanas con sesiones independientes. **Terreno** tiene formato de celular para simular el uso en obra. La demo se ejecuta en un mismo computador.

| Quién participa | Qué puede hacer |
| --- | --- |
| Trabajador o capataz | Elegir la obra, enviar fotos con comentarios, consultar alertas y adjuntar una corrección. |
| Prevencionista | Revisar permisos sectoriales, comprobar respaldos, organizar tareas y supervisar la gestión de residuos. |
| Encargado de medio ambiente | Contrastar evidencias con compromisos del proyecto, revisar plazos, asignar acciones y preparar informes. |

El resumen de cada obra muestra **qué falta y por dónde empezar**. Desde la barra lateral se accede al diagnóstico, la bandeja de terreno, los documentos, las inspecciones, los movimientos de residuos, los informes y el equipo.

| Configuración del prototipo | Ejemplo | Seguimiento |
| --- | --- | --- |
| Pequeña y mediana escala | Casa Roble | Permisos de edificación y municipales, registros sanitarios, RETC y normativa ambiental. |
| Gran escala industrial | Torres Norte | Resolución de Calificación Ambiental (RCA), antecedentes de la Declaración de Impacto Ambiental (DIA), compromisos y carta Gantt. |

La escala organiza la interfaz. El responsable debe verificar qué instrumentos y obligaciones se aplican al proyecto concreto. Torres Norte utiliza una [matriz de ejemplo anonimizada](faenas-web/rca.json).

## Instalación en Windows

Entorno probado con Python 3.12, PowerShell, Git y Ollama. Los comandos parten de una carpeta donde quieras guardar el proyecto.

~~~powershell
git clone https://github.com/hack-cchc-2026/tremendas.git
cd tremendas
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\faenas-web\requirements.txt
~~~

Para activar el análisis local, instala [Ollama](https://ollama.com/download), abre la aplicación y descarga los modelos una vez.

~~~powershell
ollama pull moondream
ollama pull qwen2.5:3b
ollama list
~~~

Con Ollama en ejecución, inicia EcoFaena desde la raíz del repositorio.

~~~powershell
.\.venv\Scripts\python.exe .\faenas-web\EcoFaena.pyw
~~~

El lanzador inicia el servicio local y abre las dos ventanas. No hace falta abrir el navegador ni ejecutar un servidor aparte. Los modelos se consultan en el equipo mediante el puerto 11434. Si no responden, revisa la disponibilidad de Ollama antes de interpretar un análisis incompleto.

## Demo paso a paso

Las cuentas y las evidencias se crean localmente. El repositorio incluye imágenes sintéticas para probar el flujo sin exponer datos de una faena real.

### 1. Conectar al equipo

1. En **Oficina**, crea una cuenta, selecciona el área de trabajo e inicia sesión.
2. En **Mis proyectos**, registra *Casa Roble* como obra de pequeña y mediana escala. Puedes adjuntar los permisos disponibles o incorporarlos después.
3. Abre la obra y entra en **Equipo de trabajo → Generar invitación**.
4. En **Terreno**, elige **Tengo una invitación · Crear cuenta**, ingresa el código y crea una cuenta de trabajador. Selecciona Casa Roble.

### 2. Registrar un hallazgo

<table>
<tr><td width="50%"><img src="Demo_camion_azul.png" alt="Camión azul con escombros visibles"></td><td width="50%"><img src="Demo_camion_sin_lona.png" alt="Vista superior de un camión rojo con escombros"></td></tr>
<tr><td><a href="Demo_camion_azul.png">Camión azul</a></td><td><a href="Demo_camion_sin_lona.png">Camión rojo</a></td></tr>
</table>

En **Terreno → Registrar**, elige *Camión o carga*, selecciona una de las imágenes de la raíz del repositorio y pulsa **Enviar y revisar**. La foto se guarda antes de solicitar la ubicación opcional. El sistema distingue las coordenadas originales de la captura de la ubicación del dispositivo al enviar.

Una respuesta posible es que se observan escombros pero falta verificar la cubierta. La persona puede comprobar el material, avisar al responsable del traslado y documentar cómo quedó protegida la carga. Una imagen aislada no demuestra la ruta, el destino ni que el vehículo haya iniciado el traslado.

### 3. Revisar, corregir y cerrar

| Estado | Qué sucede |
| --- | --- |
| **Pendiente** | El trabajador consulta en **Alertas** qué revisar, por qué importa y qué acción se propone. Oficina puede asignar una indicación y una fecha límite. |
| **En revisión** | El trabajador adjunta una nueva fotografía del resultado. Oficina compara el antes y el después. |
| **Resuelta** | El encargado registra su validación. Si la corrección es insuficiente, puede pedir otra foto y devolver la acción a pendiente. |

Las dos imágenes incluidas representan situaciones iniciales. Para mostrar el cierre se necesita una fotografía distinta que documente la medida aplicada.

### 4. Preparar el informe

En **Evidencias de terreno**, filtra por carpeta y revisa las observaciones. En **Diagnóstico IA**, selecciona los archivos que quieras contrastar entre distintos períodos. En **Informes**, elige el mes y genera el PDF o la carpeta ZIP con planillas y respaldos. El filtro exploratorio del diagnóstico no modifica el alcance mensual de la exportación.

Para probar planificación, registra *Torres Norte* como proyecto industrial. Carga una resolución de prueba con texto legible, revisa las obligaciones extraídas y completa las fechas en **Plazos y carta Gantt**. En **Residuos y traslados**, compara cantidades generadas, despachadas y recibidas. La base para SINADER del RETC requiere revisión antes de declarar.

## Cómo funciona la IA

- **Visión local con Moondream.** Analiza condiciones visibles y sugiere categorías. Cuando dos descripciones del mismo modelo coinciden, la foto puede archivarse por tema. Una alerta puede permanecer abierta aunque la imagen ya esté clasificada.
- **Recuperación de antecedentes (RAG).** [El módulo de recuperación](faenas-web/rag.py) busca términos en las evidencias y en los compromisos extraídos de la obra. Recupera también criterios de un catálogo acotado de normas con enlaces a la Biblioteca del Congreso Nacional de Chile.
- **Diagnóstico con Qwen 2.5.** [El motor de diagnóstico](faenas-web/diagnostico.py) combina extractos, observaciones y referencias candidatas para proponer acciones y formas de verificar la corrección. Las reglas de la aplicación aportan las referencias normativas.
- **Revisión humana.** La confianza en una carpeta expresa concordancia cualitativa. El responsable puede corregir la clasificación, verificar la fuente y decidir el cierre. El prototipo no certifica cumplimiento, autoriza traslados ni emite declaraciones oficiales.

El análisis utiliza extractos y puede omitir información relevante. Los documentos escaneados pueden requerir reconocimiento de texto previo. La ausencia de una alerta no demuestra que una actividad cumpla la normativa.

## Arquitectura y datos

| Componente | Responsabilidad |
| --- | --- |
| [EcoFaena.pyw](faenas-web/EcoFaena.pyw) | Ventanas PyQt6, perfiles separados y servicio local. |
| [app.py](faenas-web/app.py) y [plantillas](faenas-web/templates) | Aplicación Flask, proyectos, sesiones y persistencia SQLite. |
| [campo.py](faenas-web/campo.py) y [equipo.py](faenas-web/equipo.py) | Captura, clasificación, invitaciones, alertas y correcciones. |
| [documentos.py](faenas-web/documentos.py), [revision.py](faenas-web/revision.py) y [plazos.py](faenas-web/plazos.py) | Lectura documental, contraste de antecedentes y seguimiento. |
| [informe.py](faenas-web/informe.py) | Informe mensual en PDF con texto seleccionable. |

Por defecto, los registros y originales se guardan en `%USERPROFILE%\.tremendas-faenas\datos.sqlite`. Puedes definir `FAENAS_DATA` para usar una carpeta de datos independiente. Mantén las bases, respaldos, credenciales y fotografías reales fuera del repositorio. Utiliza datos ficticios o anonimizados en demostraciones.

## Pruebas

Desde la raíz del repositorio, en PowerShell, ejecuta cada prueba con el entorno creado en la instalación.

~~~powershell
cd faenas-web
..\.venv\Scripts\python.exe prueba_documentos.py
..\.venv\Scripts\python.exe prueba_rag.py
..\.venv\Scripts\python.exe prueba_campo.py
..\.venv\Scripts\python.exe prueba_espacio.py
~~~

Con Ollama activo y ambos modelos descargados:

~~~powershell
..\.venv\Scripts\python.exe prueba_diagnostico.py
..\.venv\Scripts\python.exe prueba_alertas_demo.py
~~~

La última prueba usa las dos imágenes sintéticas para la detección y respuestas simuladas para verificar el flujo de corrección. La salida visual puede variar según el modelo instalado.

## Impacto y próximos pasos

Queremos reducir el tiempo que el equipo dedica a reconstruir informes, detectar problemas antes de que se repitan y dar a los trabajadores una forma directa de participar en el cuidado ambiental. Para medirlo proponemos comparar el tiempo de preparación del informe mensual, la proporción de hallazgos cerrados con evidencia y el tiempo entre registro y corrección.

La siguiente etapa contempla ampliar el catálogo normativo, validar la clasificación con fotografías reales autorizadas, incorporar consultas guiadas y mejorar la trazabilidad de residuos para identificar oportunidades de reutilización y valorización.

---

**Tremendas · Hack 2026 CChC** · [Prototipo inicial de acopios, mermas y logística de bateas](prototype/README.md)
