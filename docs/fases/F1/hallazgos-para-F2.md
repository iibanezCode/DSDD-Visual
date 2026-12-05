# Hallazgos para fases posteriores

- F2 debe leer operaciones y aislar por registro el JSON truncado: F1 no lee operaciones y `status` falla con exit 2 al encontrar una incompleta. No se inventan estados ni confirmaciones de operación en F1.
- F2 debe calcular explícitamente acciones, bloqueos, fases, hallazgos y borradores: F1 los marca desconocidos o `not-implemented`.
- F3 debe fijar fuentes y contemplar reintentos y ABA: F0 S6 detectó lecturas mixtas y F1 declara `consistency.checked=false`.
- Revisar la resolución de conflictos antes de integrar `docs/workflow.md`: DSDD-2 contiene cambios del usuario en el mismo archivo. No se ha tocado dicha worktree.
- La lectura de task reutiliza `task_status`; para mappings sin `state` se reconocen exclusivamente las excepciones procedentes de ese punto y, para mappings vacíos, se consulta la existencia en el árbol Git sin leer directamente el contenido. Conviene revisar estos límites frente a futuros cambios internos del harness.
