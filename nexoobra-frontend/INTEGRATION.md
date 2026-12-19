# Integración del backend y del agente de continuidad

## Estado actual
Este PR contiene un servidor Node.js de referencia y un frontend conectado a él por HTTP, además de las reglas de negocio existentes. No reemplaza el backend que esté desarrollando el equipo. No hay una API oficial visible en el repositorio a la fecha de esta integración.

## Contrato de referencia v1 (mismo origen)
| Método y ruta | Respuesta / propósito |
|---|---|
| GET /api/health | status, aiConfigured, contractVersion, provider |
| GET /api/projects/demo/snapshot | record (revision, updatedAt, snapshot) o null; facts |
| PUT /api/projects/demo/snapshot | body: expectedRevision, snapshot. Guarda con control optimista; 409 si hay cambios concurrentes |
| POST /api/projects/demo/analyze | body: revision. Devuelve source, model, revision, facts, summary, actions, limitations. 503 sin clave, 429 por límite, 502 en error de proveedor |

### Datos
Snapshot: stock (quantity, daily, lead, reserve); crew (required, present, qualifiedAvailable, stage); order (daysToNeed, daysToDelivery, received, stage); activities (id, actual, plan); incidents (id, stage, type: material/equipment/quality). Se excluyen descripciones libres, nombres, costos, archivos y reportes médicos o de accidentes personales. El servidor valida y reconstruye objetos por lista permitida.

El backend determina las señales con las mismas reglas auditables. OpenAI Responses API recibe exclusivamente los hechos estructurados, con salida JSON Schema estricta y store:false. Valida referencias de evidencia y rechaza resultados inválidos. Las recomendaciones no se aplican automáticamente. La validez de una referencia no certifica que el texto de la recomendación sea correcto: debe revisarse.

## Conectar al backend oficial
1. Compartir URL o rama del backend y contrato de autenticación. Ajustar rutas y funciones de transformación en dist/agent-ui.js.
2. Implementar este contrato o adaptar el cliente al contrato existente; resolver proyecto/rol/contrato desde sesión de servidor, no desde el selector simulado.
3. Reemplazar archivo local por base de datos con control de versiones transaccional y auditoría; sincronizar Gantt, incidentes, estados de restricciones, costos y adjuntos mediante endpoints autorizados. En el prototipo actual, solo la revisión analítica se comparte; las otras vistas y flujos permanecen en localStorage.
4. Configurar el proveedor de IA en el backend, con límites por usuario, presupuesto, timeout y autenticación. Mantener reglas como alternativa cuando falle el servicio.
5. Probar el flujo real en ambiente de ensayo (datos ficticios), revisar resultados y luego decidir si procede un piloto con supervisores.

Referencias de implementación: https://developers.openai.com/api/docs/guides/structured-outputs y https://developers.openai.com/api/docs/quickstart.
