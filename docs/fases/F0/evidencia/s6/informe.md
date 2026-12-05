# S6 · Lecturas concurrentes

## Continuación: arnés con copias frescas

`fixtures/probe_fresh_harness.py` restaura la copia inicial antes de cada intento, calcula y conserva `before`, `after` y `observed`, normaliza rutas, fechas e identificadores y barre cada llamada `git.run`; `resultados.jsonl` contiene las 919 observaciones de esta ejecución y `resumen-continuacion.json` los recuentos, tasas y errores. C1 usa cuatro tasks e invoca `integrate --approve` con otra rama en checkout; C2 invoca `plan` y resuelve sus roles; C5 invoca `finding`. C3 mueve la ref sintéticamente; C4 alterna creación, sustitución, truncado y borrado de un registro sintético. C6 usa `probe_fresh_c6.py`, copia fresca y un proceso escritor independiente con retardo pseudoaleatorio. Los comandos de reconstrucción están en `fixtures/README.md` y los ficheros `fresh-c*-build.txt`.

| Caso | N | Antes | Después | Mixto | Error |
|---|---:|---:|---:|---:|---:|
| C1 integración real | 179 | 146 (81,6 %) | 33 (18,4 %) | 0 | 0 |
| C2 plan real | 166 | 137 (82,5 %) | 29 (17,5 %) | 0 | 0 |
| C3 ref sintética | 179 | 150 (83,8 %) | 29 (16,2 %) | 0 | 0 |
| C4 cuatro variantes | 166 | 26 (15,7 %) | 105 (63,3 %) | 0 | 35 (21,1 %) |
| C5 finding real | 179 | 25 (14,0 %) | 29 (16,2 %) | 125 (69,8 %) | 0 |
| C6 proceso escritor | 50 | 0 | 50 (100 %) | 0 | 0 |

En C4 los 35 errores se corresponden con la variante de JSON truncado y el mensaje `Invalid local state ... Expecting value`; cada variante se alternó durante el barrido. En C5 k=30, `before` tiene commit `c096d9f8…` sin bloqueo, `observed` conserva ese commit pero muestra el bloqueo nuevo y `after` tiene un commit nuevo con el bloqueo. Tras la ejecución se unificó la numeración de UUID e IDs de operación en el normalizador; los registros de esta tanda no contienen UUID y esa corrección no altera estas clasificaciones. Los porcentajes son fracciones de barreras o retardos de este arnés, no probabilidades de producción; C6 usó retardos de hasta 0,5 s y solo observó el estado posterior. El auditor debe repetir el barrido y valorar la cobertura; el estado `planning` sintético y las refs de prueba están documentados.

## Primera ejecución, conservada para contraste

Los datos originales se conservan en `resultados-anterior.jsonl` y `resultados-c*.jsonl`; el código, bajo `fixtures/probe_concurrency_*.py`, contó llamadas a `git.run`, insertó la mutación en la llamada k y comparó el status observado con los estados de referencia antes y después. Se construyeron fixtures independientes por caso, pero se restauró el mismo fixture entre intentos en lugar de copiarlo cada vez. Las comparaciones se hicieron sobre objetos JSON completos, sin normalización, porque las rutas e IDs eran los mismos dentro de cada barrido. Los recuentos originales se recogen en `resumen.json`.

| Caso | N | Antes | Después | Mixto | Error |
|---|---:|---:|---:|---:|---:|
| C1 integración reproducida | 53 | 20 (37,7 %) | 33 (62,3 %) | 0 | 0 |
| C2 crear ref | 166 | 137 (82,5 %) | 29 (17,5 %) | 0 | 0 |
| C3 mover ref | 179 | 150 (83,8 %) | 29 (16,2 %) | 0 | 0 |
| C4 crear registro | 166 | 26 (15,7 %) | 140 (84,3 %) | 0 | 0 |
| C4 cuatro variantes, combinado | 166 | 26 (15,7 %) | 105 (63,3 %) | 0 | 35 (21,1 %) |
| C5 hallazgo | 179 | 25 (14,0 %) | 29 (16,2 %) | 125 (69,8 %) | 0 |
| C6 retardo | 50 | 0 | 50 (100 %) | 0 | 0 |

En C4 combinado, los 35 errores corresponden al truncado; `resumen.json` desglosa cada variante y todos los mensajes. El control C1 de árbol idéntico da 166/166 antes, pero como antes y después coinciden no distingue las dos categorías.

**Alcance de las mutaciones.** C1-real reproduce con `update-ref` el avance obtenido de una integración real, con HEAD en otra rama. C1 adicional avanza un commit sintético sin cambiar el árbol: antes y después son idénticos y ese control no discrimina mezcla. C2 recrea una ref generada previamente por `plan`; C3 mueve esa ref de forma sintética; C5 reproduce el cambio de ref de task y ref de archivo de un hallazgo creado por `finding`, mediante dos operaciones `update-ref`. C4 modifica registros sintéticos de operación; el barrido principal crea uno y el complementario alterna creación, sustitución, truncado y borrado. C6 usa un status en subproceso y un retardo seudoaleatorio con semilla fija para crear un registro sintético.

En C5 se observó una lectura mixta, por ejemplo el punto k=30 combina el commit anterior de T01 con el bloqueo del hallazgo nuevo; los objetos completos están en `resultados-c5.jsonl`. En C4, JSON truncado puede devolver código 2 con `Invalid local state ... Expecting value`. Las tasas describen la distribución de los puntos barridos o de los retardos de este arnés, no una probabilidad de producción. La primera ejecución no satisfacía el método completo porque reproducía refs; la continuación documentada arriba emplea las llamadas reales y copias frescas.

Para F3: fijar rama y SHA de integración y comparar huellas antes y después detectaría un cambio de SHA persistente, pero no garantiza una instantánea coherente de refs de task, hallazgos, operaciones o borradores; tampoco detecta ABA si el valor vuelve al original. Una escritura entre lecturas puede dar mezcla aun con una huella estable en otro ámbito. La prueba necesita ganchos de barrera alrededor de cada lectura pertinente, incluyendo `git.run` y ficheros de estado, así como una política de lectura o reintento para JSON parcial. Los borradores de proposal usan `<state>/drafts/<product.key>/<ref>.json` (`proposals.py`); deben incluirse en el diseño de F3 aunque esta prueba de status no los cubra.
