# Integración propuesta con el backend del equipo

El frontend actual es estático y utiliza datos simulados y localStorage. Este documento **propone** un contrato; no representa una API existente.

## API mínima para un piloto

| Método y ruta propuesta | Finalidad |
|---|---|
| GET /api/projects/:id/activities | Actividades, plan, avance real, dependencias y fechas |
| POST /api/projects/:id/reports | Recibir reportes de terreno con identificador idempotente |
| GET /api/projects/:id/restrictions | Restricciones visibles según rol y contrato |
| PATCH /api/projects/:id/restrictions/:rid | Asignar, gestionar y verificar restricciones con historial |
| GET /api/projects/:id/resources | Existencias, consumos, pedidos y disponibilidad de cuadrillas |
| GET /api/projects/:id/costs | Costos filtrados del lado del servidor según autorización |
| POST /api/projects/:id/attachments | Adjuntos privados, con validación y acceso explícito |

## Integración por etapas

1. Acordar con el equipo el esquema de datos y la autenticación; el servidor debe validar el proyecto, rol y ámbito de cada petición.
2. Sustituir la persistencia local por una capa de servicio con API, sin cambiar la interacción de los perfiles.
3. Agregar cola de reportes sin conexión con reconciliación, idempotencia y estado de sincronización visible.
4. Mantener reglas deterministas verificables; si se integra IA generativa, usarla del lado del servidor para resumir restricciones y sugerir acciones con referencias a la evidencia. No autorizar compras, cambios de cronograma ni calificar accidentes automáticamente.
5. Validar con datos ficticios y pruebas de acceso cruzado entre roles antes de un piloto con datos reales.

No guardar credenciales en el navegador. Los documentos médicos requieren almacenamiento privado y permisos específicos; no incluirlos en prompts ni en exportaciones generales.
