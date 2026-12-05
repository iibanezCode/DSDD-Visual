# Implementación F3

F3 está implementada, **sin auditoría independiente**, sobre F2 también no auditada. Rama `visual-snapshot`, base `38823f6bda615ec8c5628fc6f9bf79bb6c0efc07`, HEAD limpio `d598d18aa522a1152371d7b8d2ac8b72c1ed3383`. La implementación captura refs de integración y DSDD por intento, reutiliza lecturas Git por SHA dentro del intento, compara huellas de refs y estado, descarta intentos anteriores y devuelve `consistency` con estabilidad observada y fuentes cambiadas. El plazo termina y recoge los grupos de procesos Git; no constituye un límite absoluto de todo el comando, como se detalla abajo.

La suite completa corrió **una vez**, sola: **202 pruebas, 0 fallos/errores/saltos, 462,444 s**, sin perder los 188 IDs de F2 ([G1](evidencia/g1/run-final.txt), [resumen](evidencia/g1/resumen.json)). Las 14 pruebas de coherencia pasaron tres veces ([G2](evidencia/g2/)); el listado de adaptaciones de F1/F2 está en [tests modificados](evidencia/g1/tests-modificados.md). En 30 ejecuciones E19 con 40 tasks y árbol limpio, mediana **1,662 s**, p95 **1,732 s**, máximo **1,788 s** y 0 fallos ([medición final](evidencia/medicion/e19-30-final.summary.json), [datos](evidencia/medicion/e19-30-final.jsonl)). La base F2 tuvo mediana 5,324 s en 10 ejecuciones con carga concurrente; su perfil observó 502 llamadas Git y 273 distintas ([perfil](evidencia/medicion/perfil-base.md)). No se añadió precarga de planes: la caché y captura de refs cumplen el objetivo de medición.

La comparación de datos F2/F3 sobre E19 coincide salvo campos temporales, de harness y coherencia ([comparación](evidencia/consistencia/f2-vs-f3-final.json)). `status` y `validate` son idénticos en un fixture aislado ([no regresión](evidencia/no-regresion/small-final.json)); 20 lecturas dejaron iguales 385 ficheros, 32 locks, 19 operaciones y 2 borradores ([no escritura](evidencia/no-escritura/resultado-final.json)). F3b se mantiene separada; no se modificaron módulos de `status`, `validate` ni `docs/workflow.md`.

| Criterio | Resultado | Evidencia y límites |
| --- | --- | --- |
| F3-A1 | Cumple | G1 202/202 y tres repeticiones de 14 tests; ningún ID F2 perdido. |
| F3-A2 | No verificado íntegramente | El reintento y la inestabilidad usan refs Git reales con HEAD en otra rama, pero el cuerpo del snapshot es un lector sintético; no se ha probado ese cambio sobre el producto completo. |
| F3-A3 | No verificado íntegramente | Se prueban cambios en refs y estado, además de ABA y restauración de metadata; faltan algunas combinaciones específicas de alta, baja y movimiento por cada clase de ref y archivo ([límites](evidencia/consistencia/limites.md)). |
| F3-A4 | No cumple | Las pruebas comprueban que se recogen uno y ocho procesos Git al agotar el plazo y que un reintento se puede omitir por presupuesto. El descubrimiento de producto ocurre antes del reloj y las lecturas locales no se cancelan individualmente: no hay plazo absoluto de todo el proceso. |
| F3-A5 | Cumple | Caché reiniciada por intento; rechazo de revisiones móviles y restauración de funciones probados; [131 claves E19](evidencia/cache/claves-final.json), ninguna con `HEAD` ni ref móvil. |
| F3-A6 | Cumple | 30/30 ≤ 10 s, mediana 1,662 s, commit y `dirty_hash` limpio registrados. |
| F3-A7 | Cumple | F3b separada, [diff](evidencia/git/diff-stat.txt) y comparación de comandos. |
| F3-A8 | Cumple | [33 ejemplos y salida real](evidencia/schema/resultados.json); cuatro inválidos nuevos y pruebas de invariantes. |
| F3-A9 | Cumple | [Huellas](evidencia/entorno/comparacion.txt): contenido de estado y caché, sin seguimiento de main y cambios de DSDD-2 sin diferencias; ninguna rama o worktree nueva. Los recursos temporales de la suite crecieron en 40 entradas, que se conservan. |
| F3-A10 | Cumple | Documentación, dos commits sin atribución a IA, árbol limpio, [hallazgos F4](hallazgos-para-F4.md) y manifiesto presentes; sin auditoría ni cierre. |

`stable=true` significa únicamente que las huellas extremas coincidieron: ABA y reescrituras con tamaño y fecha restaurados pueden no detectarse. F4 debe imponer un plazo externo al grupo de procesos completo y tratar `blocked_by: null` y `phases.ready` como desconocidos. F2 conserva los criterios no demostrados y la desviación que ya se documentaron; no se han revalidado ni se presentan como resueltos.
