# NexoObra — Hack CChC 2026 / Track 02

## Prototipo
Aplicación de demostración en HTML/CSS/JS. Cinco perfiles simulados. Datos ficticios y persistencia en localStorage. No contiene credenciales, no ofrece seguridad multiusuario ni realiza compras o calificación laboral de accidentes.

## Rutina de obra
Control de avance y restricciones: registro de terreno → revisión por área → detección de riesgo → asignación → gestión → evidencia → confirmación de liberación. La Gantt muestra avance físico y alertas por actividad, sin recalcular automáticamente fechas.

## Demostración reproducible
1. En Administrador general, abrir Restricciones.
2. Pulsar Simular faltante: 240 sacos, 80/día, plazo 4 días, reserva 1. Cobertura = 3 días; faltan 160 para objetivo de 400. Riesgo de interrupción de 1 día bajo supuestos constantes.
3. Cambiar a Jefe de costos. Abrir Restricciones. Iniciar gestión. Simular recepción. El motor cambia la acción a Por verificar. Confirmar liberación.
4. Abrir Recursos y proveedores: simular ausencias (12 requeridos, 8 presentes, 3 candidatos, brecha de 1) y atraso (necesidad 2 días, entrega 5). Las tareas se asignan a Planificación y Costos. Resolver las condiciones y verificar.
5. Volver al administrador y consultar Gantt. Descargar evidencia en Restricciones.

## Decisiones técnicas
- Reglas deterministas, auditables y reproducibles; modelo generativo de IA pendiente.
- Detección idempotente por clave de reporte o episodio activo; historial conserva eventos.
- Revisión humana: no se autorizan compras, reasignaciones, cambios de fechas ni liberaciones automáticamente.
- El supuesto de stock y entrega no es una proyección validada. No afirmar ahorro real ni impacto cuantificado en terreno.
- La información personal médica queda fuera del motor. Los perfiles son de demostración, no controles de acceso del servidor.
- Para piloto: autenticación y permisos por proyecto, rol y contrato, base D1 o equivalente, almacenamiento de adjuntos, integración API de IA con credencial de servidor, sincronización offline, integración ERP/bodega, pruebas con supervisores y datos autorizados.

## Verificación técnica
Ejecutar `node --test tests/rules.test.cjs` y `node --check dist/*.js` por archivo.
Pruebas de interfaz realizadas con datos ficticios en la vista previa.
