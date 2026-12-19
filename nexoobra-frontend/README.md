# NexoObra — Hack CChC 2026 / Track 02

## Prototipo
Aplicación de demostración en HTML/CSS/JS. Cinco perfiles simulados. Datos ficticios y persistencia en localStorage; revisión analítica compartida vía servidor local de referencia. No contiene credenciales, no ofrece seguridad multiusuario ni realiza compras o calificación laboral de accidentes.

## Rutina de obra
Control de avance y restricciones: registro de terreno → revisión por área → detección de riesgo → asignación → gestión → evidencia → confirmación de liberación. La Gantt muestra avance físico y alertas por actividad, sin recalcular automáticamente fechas.

## Demostración reproducible
1. En Administrador general, abrir Restricciones.
2. Pulsar Simular faltante: 240 sacos, 80/día, plazo 4 días, reserva 1. Cobertura = 3 días; faltan 160 para objetivo de 400. Riesgo de interrupción de 1 día bajo supuestos constantes.
3. Cambiar a Jefe de costos. Abrir Restricciones. Iniciar gestión. Simular recepción. El motor cambia la acción a Por verificar. Confirmar liberación.
4. Abrir Recursos y proveedores: simular ausencias (12 requeridos, 8 presentes, 3 candidatos, brecha de 1) y atraso (necesidad 2 días, entrega 5). Las tareas se asignan a Planificación y Costos. Resolver las condiciones y verificar.
5. Volver al administrador y consultar Gantt. Descargar evidencia en Restricciones.

## Decisiones técnicas
- Reglas deterministas, auditables y reproducibles; integración generativa implementada con OpenAI Responses API, pendiente de credencial y prueba real.
- Detección idempotente por clave de reporte o episodio activo; historial conserva eventos.
- Revisión humana: no se autorizan compras, reasignaciones, cambios de fechas ni liberaciones automáticamente.
- El supuesto de stock y entrega no es una proyección validada. No afirmar ahorro real ni impacto cuantificado en terreno.
- La información personal médica queda fuera del motor. Los perfiles son de demostración, no controles de acceso del servidor.
- Para piloto: autenticación y permisos por proyecto, rol y contrato, base D1 o equivalente, almacenamiento de adjuntos, integración API de IA con credencial de servidor, sincronización offline, integración ERP/bodega, pruebas con supervisores y datos autorizados.

## Verificación técnica
Ejecutar `node --test tests/rules.test.cjs` y `node --check dist/*.js` por archivo.
Pruebas de interfaz realizadas con datos ficticios en la vista previa.

## Nueva integración de referencia: IA generativa y API

El servidor local Node.js (20.6+; recomendado 22 o superior) sirve el frontend y conserva una revisión de datos operacionales en disco. No requiere instalar paquetes. **No es el backend oficial del equipo**: la integración final depende de su API y autenticación.

```sh
node backend/server.cjs
```

Abrir http://127.0.0.1:8000. En Administrador general → Agente IA: conectar, publicar datos operacionales, revisar evidencia calculada. Sin clave, la conexión y las reglas funcionan pero el botón de IA permanece deshabilitado.

Para habilitar OpenAI, copiar `backend/.env.example` a `backend/.env` y configurar allí la clave propia del proyecto, sin subirla al repositorio. Ejecutar `node --env-file=backend/.env backend/server.cjs`. Modelo configurable vía OPENAI_MODEL (por defecto gpt-4.1-mini; sujeto al acceso de la cuenta). La llamada externa puede generar consumo de API. No se ha ejecutado contra una clave real en este entorno.

Pruebas: `node --test tests/*.test.cjs` (23 aprobadas, incluido HTTP con proveedor simulado). La interfaz nueva debe verificarse en navegador real del equipo; el ejecutable Chromium local no estuvo disponible.

El servidor solo escucha en 127.0.0.1, no acepta orígenes externos ni hospeda archivos de configuración. No desplegar públicamente sin autenticación por proyecto, permisos por rol, controles de consumo y almacenamiento adecuado. El frontend estático anterior sigue disponible, pero no puede ejecutar la API. No enviar datos reales ni exponer credenciales.

## Repositorio compartido
Esta rama incluye el servidor TCP y los agentes Python de Tremendas junto al frontend web con el logotipo de NexoObra. Consulta las instrucciones de arranque y pruebas del [README de la raíz](../README.md) y la [correspondencia de roles y pendientes de integración](INTEGRATION.md). Ambos sistemas siguen siendo independientes; no hay sincronización HTTP↔TCP implementada.
