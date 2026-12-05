# Información para F4

- F2 y F3 están implementadas pero no auditadas. Se conserva la cobertura parcial de F2 y su desviación `phases.blocked_by: null` ante findings desconocidos; el visor debe representar ese `null` como desconocido. `phases.ready` sigue sin calcularse.
- `consistency.stable` significa solo que las huellas anteriores y posteriores coinciden; ABA y reescrituras de estado que restauren tamaño y `mtime` no se detectan. `changed` indica etiquetas de la última comparación y `attempts` la cantidad de intentos efectuados.
- La expiración detectada dentro de `snapshot.run` devuelve exit 5, `cycle-timeout` y `retryable: true`; los procesos Git lanzados allí se terminan y esperan. **El descubrimiento inicial del producto sucede antes del temporizador y las lecturas de archivos locales no son cancelables individualmente**, por lo que `--budget` no garantiza un límite absoluto de todo el proceso. El visor necesita un timeout externo y debe terminar el proceso completo, sin presentar una salida truncada como válida.
- Los hallazgos históricos ambiguos conservan `retryable: true`; no reintentar sin límite por ese campo. No se infiere obsolescencia ni confirmación de entrega.
- Siguen pendientes del usuario el protocolo manual de S1, el caso S4 con producto real y la integración de la rama; `docs/workflow.md` puede entrar en conflicto con cambios de DSDD-2.
