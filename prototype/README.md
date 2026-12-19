# Control semanal de obra activa � Tremendas

Primer prototipo de captura manual, c�lculo de KPIs e informe. Abrir
`prototype/index.html` en un navegador; no requiere instalar paquetes.
Las semanas se guardan localmente en el navegador y se pueden exportar a JSON.
No existe autenticaci�n ni almacenamiento compartido todav�a.

## Fuentes de requisitos

- Control Semanal de Acopios, Excavaci�n, Mermas y Bateas en Obra Activa.pdf:
  flujo de trabajo, balance semanal, mermas, bateas, costo y conciliaci�n.
- Arquitectura Completa de IA para Control Semanal en Obra Civil Activa.pdf:
  m�dulos de captura, predicci�n, auditor�a y reporte.

El prototipo web usa JavaScript para ser ejecutable inmediatamente. La
implementaci�n productiva del pipeline Python se desarrollar� aparte.

## Lo que hace ahora

1. Ingresa proyecto, semana y frente de trabajo.
2. Concilia excavaci�n, acopios, reutilizaci�n y retiros en m� sueltos.
3. Calcula y alerta mermas por partida, llenado y pureza de bateas.
4. Calcula costo neto por m� de avance, compara tonelaje estimado y certificado.
5. Exporta entradas y resultados de las f�rmulas para conservar su trazabilidad.

Los umbrales de 10%, 80%, 92% y presupuesto + 2 puntos porcentuales
proceden del documento y son par�metros iniciales del caso, no est�ndares
universales. Los datos precargados son ficticios.

### Decisiones de ingenier�a

- La brecha incorpora el cambio de acopio y reutilizaci�n a diferencia de la
  f�rmula simplificada del documento. Solo es v�lida si el sistema no tiene
  otros ingresos o egresos no registrados. Usa el mismo estado volum�trico
  para todas las partidas. Una brecha superior a �10% solicita revisi�n.
- La merma requiere vol�menes comparables, atribuibles al mismo material y
  per�odo. Un volumen de residuos superior al ingreso es inconsistente
  con ese supuesto y se marca.
- La pureza calculada es 100 menos el porcentaje de contaminaci�n ingresado;
  la base de medici�n (�rea visible o volumen) deber� quedar registrada al
  conectar la visi�n artificial. No son equivalentes autom�ticamente.
- Peso estimado = volumen suelto de las gu�as � densidad aparente.
  Un ticket de peso por s� solo no valida el volumen ni es suficiente para
  recalibrar simult�neamente esponjamiento y densidad.
- No se calcula tendencia de costo todav�a. No se autorizan pagos ni despachos.

## Arquitectura futura

**Captura IA    Motor exacto    Auditor�a y predicci�n IA    Informe**

| M�dulo | Entrada | Salida | Estado |
|---|---|---|---|
| Segmentaci�n visual | Foto etiquetada de batea/acopio | clases y proporciones por �rea, incertidumbre | Pendiente de datos y validaci�n |
| Profundidad/llenado | Fotos rectificadas, escala, marcas y dimensiones | m�, m�todo, error esperado | Pendiente |
| OCR de gu�as/romana | imagen o PDF de gu�a | campos con valores y confianza, revisi�n humana | Pendiente |
| ML supervisado | historial, contexto del suelo, densidad y medici�n real | pron�stico de esponjamiento, merma y demanda | Pendiente |
| Detecci�n no supervisada | hist�rico de hechos semanales | puntaje de anomal�a y variables relevantes | Pendiente |
| Copiloto ejecutivo | KPIs y alertas verificadas | minuta con referencias a registros | Pendiente |

Priorizar segmentaci�n, pron�stico supervisado y detecci�n de anomal�as
cuando exista un conjunto de datos. Validar contra una l�nea base manual,
con partici�n temporal por semana/obra para evitar fuga de informaci�n.
No publicar m�tricas de rendimiento hasta medirlas.

## Interfaz del n�cleo

`ObraMotor.calcular(input)` recibe los campos exportados por la aplicaci�n.
Cada futuro m�dulo Python deber� entregar un valor finito, unidad,
identificador de evidencia, origen (medido/estimado), m�todo, confianza,
fecha y estado de validaci�n. Solo los valores revisados alimentar�n el
n�cleo. Mantener los valores originales e hist�ricos, sin sobreescribirlos
durante una recalibraci�n. El registro de demostraci�n identifica su origen
como manual y declara `model_connected: false`.

## Pruebas

`node prototype/test.js` ejecuta 13 verificaciones del n�cleo matem�tico.

