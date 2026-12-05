# Coherencia F1

`docs/snapshot.md` describe `consistency: {"checked": false}` y enumera discovery, HEAD de docs, `proposals.frozen` y `tasks.task_status` como lecturas de refs móviles; la comprobación de existencia de un plan en el árbol usa el commit obtenido para la task. No se fijan todos los refs ni se garantiza una vista atómica. F0 S6 registró lecturas mixtas y JSON de operación truncado; F1 no lee operaciones y deja la solución de coherencia para F3.
