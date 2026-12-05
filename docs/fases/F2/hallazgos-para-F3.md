# Salida técnica para fases posteriores

- `consistency.checked` sigue siendo `false`; discovery, HEAD de docs, proposals, releases, refs de task e integración, planes, refs de findings y ficheros locales se leen en momentos distintos. F0 S6 detectó lecturas mixtas y ABA; no se ha implementado fijación, reintento ni detección de coherencia.
- F2 no calcula `phases.ready`: los impedimentos por artefactos de otros repos no pueden verificarse contra `status`. No se infiere que una fase esté lista a partir de `blocked_by`.
- Si fallan los findings de una proposal, `phases.blocked_by` es `null` en vez del objeto exigido literalmente por el plan F2. La ampliación del esquema declara el desconocido y evita inventar un mapa vacío; la compatibilidad debe decidirse al revisar el contrato.
- Un finding histórico ambiguo conserva el `retryable: true` de `Blocked`, aunque la ambigüedad pueda ser estable. No existe clasificación de obsolescencia ni identificación de la confirmación de `deliver`.
- La integración de la rama y el posible conflicto de `docs/workflow.md` con DSDD-2 siguen pendientes; F2 no ha modificado ese fichero.
