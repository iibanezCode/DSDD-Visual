# Auditoría independiente del Plan de DSDD-Visual

**Objeto auditado:** [`plan-dsdd-visual.md`](plan-dsdd-visual.md), 527 líneas, fechado el 4 de diciembre de 2026.

**Harness de referencia:** `/Users/igoribanez/Documents/Personal/DSDD`, commit `8b2a58b`, rama `main`, versión informada `0.1.0`, `local_changes: true`.

**Fecha de la auditoría:** 4 de diciembre de 2026.

**Naturaleza:** auditoría de solo lectura. No se ha implementado código del producto ni se ha modificado ningún archivo versionado del plan, del harness o de los productos. El único artefacto entregado es este informe. Las pruebas se ejecutaron en directorios temporales y con `--state-dir` temporal; no se escribió en `~/.local/state/dsdd`. La ejecución de `uv run --script` puede crear `__pycache__` ignorado dentro del harness; es precisamente el hallazgo A-07.

---

## 1. Resumen y veredicto

El plan es sólido en lo que más importa para un monitor: separa lectura, modelo y presentación; declara la procedencia de cada dato; distingue lo que DSDD sabe de lo que no; y propone pruebas con el harness real y fixtures aislados. La arquitectura de §5 y la estrategia de §10 son una buena base. El alcance V1 también es coherente con el documento previo: un producto cada vez, sin acciones, sin modelos de IA y sin escribir en el producto.

Dicho eso, **el plan no está listo para pasar a F1 tal como está escrito**. Hay cuatro correcciones que cambian el producto, no solo la redacción:

1. **La latencia real es cuadrática, no lineal en tasks × refs.** `status` llama a `proposals.findings` una vez por task desde `tasks.blockers`, y `findings` recorre a su vez todas las tasks. La sonda independiente da 11,4 s con 10 tasks, 62,3 s con 25 y 171,2 s con 40. El refresco de 10 s ya falla en el primer escalón de E19 y A16 no lo detecta porque solo exige "no solapar".
2. **Varias fuentes marcadas como contractuales (C) no están en el contrato documentado.** `docs/workflow.md` documenta `status` con las claves `tasks`, `operations`, etc., pero no la forma de cada fila de task, ni `sprints`, ni `ready_to_test`, ni `operations[].pending/blocker`. El test de contrato propuesto no puede proteger lo que el contrato no promete.
3. **Falta la superficie de hallazgos y de reinicios.** La instantánea de §5.1 no incluye `status.findings`; `tasks.blockers` omite los hallazgos con `phase` y los de tasks integradas o canceladas. Además, una revisión de proposal puede reiniciar una task y hacerla retroceder de columna sin que el visor lo explique.
4. **La limitación sobre las confirmaciones de delivery es falsa.** `deliver` sin `--preview` devuelve `state: "blocked"` con un blocker de confirmación y `_operation` guarda la operación como `blocked`; `status.operations` la muestra. La aprobación de integración sí es invisible, pero la confirmación de entrega no.

**Veredicto:** *apto con condiciones*. La dirección es correcta y el producto es viable, pero F0/S2 debe ser un gate real antes de F1, y hay que corregir A-01, A-02, A-03, A-04, A-05, A-06 y A-07 antes de comprometer alcance, intervalo y criterios de aceptación.

### 1.1 Veredicto por dimensión

| Dimensión | Veredicto | Hallazgos |
| --- | --- | --- |
| Fuentes y contrato | Parcial: hay fuentes suficientes, pero la clasificación C está inflada y el versionado no identifica el commit del harness | A-03, A-08, A-17 |
| Rendimiento y refresco | No viable tal como está comprometido | A-01, A-02, A-13 |
| Modelo de estados y operaciones | Casi completo, con huecos en hallazgos, reinicios y entrega | A-04, A-05, A-06, A-09, A-12 |
| Solo lectura | Correcto en el producto; incompleto respecto al checkout del harness | A-07 |
| Seguridad y privacidad | Insuficiente en la capa de presentación | A-10, A-11 |
| Pruebas y aceptación | Buena base, pero criterios que pueden pasar sin demostrar lo importante | A-07, A-14 |
| Instalación | Razonable; el "sin red" no está garantizado en frío | A-11 |
| Interfaz (D1) y empaquetado (D2) | Recomendaciones razonables; S1/S3 siguen siendo necesarios | A-14 |
| Estimaciones | Optimistas para el alcance de F0/F1 | A-15 |

### 1.2 Los tres cambios que más importan

1. **Medir antes de comprometer.** S2 debe ejecutarse primero y con el tamaño real del producto; si el ciclo supera el intervalo, el intervalo por defecto no puede ser 10 s. La alternativa de leer git por cuenta propia duplica reglas del harness y debe entrar en el presupuesto, no solo en R1.
2. **Reescribir el contrato y sus pruebas.** O el harness documenta la forma de `tasks[]`, `sprints[]` y `operations[]`, o el visor los trata como internos (I), con golden tests y degradación. El `harness.executed` actual no basta para saber qué commit se está ejecutando.
3. **Añadir las ausencias que el usuario notará.** Hallazgos con fase, reinicios por revisión, confirmaciones de entrega y operaciones obsoletas son justo los casos en los que un monitor puede mentir sin querer. Si no entran en V1, deben figurar en §13 con una explicación visible, no solo en una nota.

---

## 2. Alcance, método y reproducibilidad

### 2.1 Qué se ha leído

Se han abierto y contrastado, entre otros:

- El plan completo y el documento previo `dsdd-addon-visual.md`.
- `src/dsdd/queries.py`, `tasks.py`, `proposals.py`, `storage.py`, `workspace.py`, `cli.py`, `agents.py`, `version.py`, `errors.py`, `deliver.py`, `git.py`.
- `docs/workflow.md` (contrato de "Structured command results"), `docs/hooks.md`, `reference/data-model.md` (§2, §4.1, §4.3, §4.7, §4.7.4, §4.13, §4.18, §5), `reference/roles.md`, `skills/dsdd-status/SKILL.md`.
- La evidencia previa de `docs/evidence/status-probe/` y las pruebas de `tests/` relevantes (`test_sprint_groups.py`, `test_delivery_confirmation.py`, `test_restart_repairs.py`).

No se ha confiado en la evidencia previa: cada afirmación que se cita se ha vuelto a comprobar en el código o con una sonda propia.

### 2.2 Sonda de escala

Se construyó un fixture temporal con tres repositorios (`docs`, `server`, `client`), un `product.yaml` válido, un `setup` real, una proposal congelada con un sprint implícito y N tasks sin plan. Se ejecutó `status` en proceso, contando las llamadas a `git.run` y midiendo el tiempo de pared. El script quedó fuera del repositorio, en el directorio temporal de la sesión; no forma parte de la entrega.

| Tasks | Llamadas a `git.run` | `status` (s, en proceso) |
| ---: | ---: | ---: |
| 3 | 114 | 1,76 |
| 10 | 730 | 11,43 |
| 25 | 4.030 | 62,33 |
| 40 | 10.030 | 171,16 |

El resultado del plan con 3 tasks (2,13 s) es coherente con esta medición; la diferencia es del fixture y de la máquina. La extrapolación cuadrática a 100 tasks da del orden de 18–20 minutos por ciclo; no se midió porque el propio límite de IDs (`T\d{2}`) impide generar 100 tasks en una sola proposal con el patrón `T01…T100`.

### 2.3 Otras comprobaciones puntuales

- **Descubrimiento:** con un estado nuevo, `workspace.discover` desde la carpeta común no-git falla; con el producto ya registrado por `setup`, resuelve correctamente. La afirmación del plan de que "no encuentra nada salvo con `--root`" es solo cierta antes del registro.
- **`planning`:** una task con rama pero sin `plan.yaml` devuelve `state: "planning"` y un `commit` que no contiene `docs/plans/<proposal>/<task>/plan.yaml` (`git cat-file -e` devuelve 128).
- **YAML roto:** `status` con un `plan.yaml` malformado termina con código 2 y un error de parseo; no devuelve una instantánea parcial.
- **Bytecode en una copia limpia:** en una copia del harness sin `__pycache__` y con la caché de `uv` ya poblada, `uv run --script scripts/workflow.py --help` creó 25 ficheros `.pyc` bajo `src/dsdd/__pycache__` y `scripts/__pycache__` (0 antes, 25 después). No se midió el arranque con la caché de `uv` vacía (A-11).

### 2.4 Límites de esta auditoría

No se ha probado la pestaña del navegador de Orca, ni Docker, ni un producto real de `Projects/*`; eso corresponde a S1, S4 y S5 del plan. Tampoco se ha probado una operación mutadora concurrente con `status` (S6). Los resultados de escala son de un fixture sintético y deben repetirse con un producto real antes de fijar el intervalo.

---

## 3. Hallazgos

### 3.1 Tabla índice

| ID | Severidad | Sección del plan | Hallazgo | Evidencia | Recomendación |
| --- | --- | --- | --- | --- | --- |
| A-01 | crítico | §4, §5, §12 (S2), R1 | La complejidad real de `status` es O(tasks²), no O(tasks × refs) | `queries.py:56,79,98`; `tasks.py:66`; `proposals.py:357-374`; sonda: 11,4 s (10), 62,3 s (25), 171,2 s (40) | S2 como gate; no comprometer 10 s; pedir al harness un `status` con `findings` calculado una vez o un resumen cacheado |
| A-02 | alto | §9.1, §14 A16, §10.1 E19 | A16 puede pasar con ciclos de 171 s porque solo exige no solapar; E19 no mide la frescura real | A16; sonda de 10/25/40 tasks | Añadir "el ciclo termina dentro del intervalo en el tamaño objetivo" o declarar la frescura real; E19 con proposals y tasks |
| A-03 | alto | §3, §9.4, §14 A22 | Se marcan como C campos que no están en `workflow.md`; `harness.executed` no identifica el commit | `docs/workflow.md:134`; `queries.py:90-92,105-109`; `version.py` | Reclasificar como I/D; golden schema contra commit fijado; registrar el commit del harness en la instantánea |
| A-04 | alto | §3, §5.1, §5.3 | La instantánea no incluye `status.findings`; los hallazgos con `phase` y los de tasks integradas/canceladas no aparecen en `blockers[]` | `tasks.py:69`; `queries.py:79,94-99`; §5.1 | Añadir `findings` a la instantánea; zona global o insignia "fase"; test E6b |
| A-05 | alto | §1.3, §5.4, §13.1 | Las confirmaciones de delivery sí dejan una operación `blocked` registrada | `deliver.py:991-992,1009-1011`; `cli.py:260-267`; `storage.py:162-168`; `docs/workflow.md:9-12` | Corregir §1.3/§13.1; clasificar `deliver` bloqueado como confirmación; test E21 |
| A-06 | alto | §5.2, §5.3, §13 | No se modelan reinicios, revisiones de proposal ni `addresses`; una task puede retroceder de columna sin explicación | `reference/data-model.md:115-125,222-254`; `queries.py:82-83`; `proposals.py:99-137` | Insignia "reinicio/revisión"; leer `restarts/` o explicar la regresión; test E22 |
| A-07 | alto | §11, §14 A5 | La prueba de no-escritura no cubre el checkout del harness; `uv run --script` crea `__pycache__` allí | Copia limpia: 0 → 25 `.pyc`; `.gitignore`; `version.py:20-27` | `PYTHONDONTWRITEBYTECODE=1`; incluir el harness en A5 o documentar la excepción |
| A-08 | medio | §2.7, §6.2 | La afirmación de descubrimiento es imprecisa: un producto registrado sí se descubre desde la carpeta común no-git | `workspace.py:151-195`; sonda: estado nuevo falla, registrado resuelve | Reutilizar `workspace.discover` o replicar su registro; corregir §2.7; test de carpeta común registrada |
| A-09 | medio | §3, §5.7 | `commit == null` no significa "sin plan": `cancelled` también es null; `planning` tiene commit sin `plan.yaml` | `tasks.py:43-50`; sonda `git cat-file -e` 128 | Decidir por `state`; no leer plan en `planning`; `draft` se muestra como borrador, no como "0/m" |
| A-10 | medio | §11, §7 | No se trata el escape de HTML/JS ni CSP; títulos, blockers, hallazgos y preguntas son texto arbitrario | §11 solo cubre red; no hay mención de `textContent`, `innerHTML` ni CSP | Renderizar con `textContent`; CSP; `nosniff`; test con `<script>` en un título y un blocker |
| A-11 | medio | §12.1, §14 A23 | "Sin red" no está garantizado en frío: `uv run --script` resuelve `PyYAML==6.0.3` y puede descargar Python | `scripts/workflow.py:2-6`; prueba en caliente 0,36 s con caché; en frío no medido | `uv run --offline` tras un warm-up documentado, o venv propio; documentar el arranque en frío |
| A-12 | medio | §5.1, §5.4 | Las operaciones no tienen edad en `status`; una pregunta `pending` antigua se presenta como espera actual | `queries.py:90-92` (sin `updated`); `storage.py:162-168` no purga; `cli.py:260-267` | Leer `updated`, mostrar edad y marcar "posiblemente obsoleta"; cruzar con `status.actions` |
| A-13 | medio | §9.1, §9.2 | Cualquier fallo se reintenta cada ciclo, incluidos los permanentes (YAML inválido, exit 2/3); no hay backoff | §9.1; `errors.py`; `status` con YAML roto sale 2 | Clasificar transitorio/ permanente; backoff o reintento manual para diagnósticos estables |
| A-14 | medio | §14 | Huecos de trazabilidad: A4 no es verificable ahora, A20 es manual, A22 no cubre los campos no contractuales, faltan criterios para A-04/A-05/A-06/A-07/A-10/A-12 | §14; A-03; A-07 | Matriz requisito → fuente → prueba → AC; añadir AC de hallazgos con fase, reinicio, delivery bloqueado, no-escritura del harness y escape |
| A-15 | medio | §12 | Estimaciones optimistas: F0 1–2 días para S1–S6; F1 3–6 para núcleo + 14 escenarios; no hay gate tras S2 | §12; alcance de F0/F1 | Separar S2 como primer entregable; reestimar tras S2/S4; meter la alternativa de lector propio en el total |
| A-16 | bajo | §10.1 E19 | El límite `T\d{2}` permite 100 IDs por proposal (T00–T99); `T01…T100` falla y la distribución de 100 tasks cambia el coste | `proposals.py:18,99`; sonda con `T{i:02d}` | Especificar T00–T99 y repartir 100 tasks en varias proposals; medir ambos casos |
| A-17 | bajo | §3, §5.2 | Se ordena por `priority` y `opened`, pero ninguna de las dos figura en la tabla de fuentes | §5.2; `proposals.py:111,472` | Añadir ambas fuentes y su procedencia; probar orden con prioridades y fechas |
| A-18 | bajo | §5.1, §5.4 | `status.operations[].command` es solo el subcomando; `pending_role` no está en `status` | `queries.py:90-92`; `storage.py:144-146`; `agents.py:89` | Definir `command` como línea completa o separar `subcommand`/`args`; mostrar el rol de `waiting-role` |
| A-19 | info | §6.2, §13.7 | Multiproducto: la decisión de excluirlo es coherente, pero la redacción de §2.7/§6.2 sugiere que el harness siempre bloquea; `status.product` es un nombre, no una ruta | `queries.py:105`; `workspace.py:185-193` | Aclarar "un producto por instancia; varios → error explicativo"; documentar que `product` es nombre |

### 3.2 Fichas de los hallazgos principales

#### A-01 · La latencia es cuadrática y el plan la subestima

**Evidencia.**

- `queries.py:56` calcula `sprint_progress`, que llama a `task_status` para cada task (`queries.py:21-27`).
- `queries.py:79` llama a `tasks.blockers` para cada task.
- `tasks.py:66` llama a `proposals.findings(product, proposal)` dentro de `blockers`.
- `proposals.py:357-374` recorre **todas** las tasks de la proposal y, por cada una, hace `repo.head()`, `git.resolve`, dos `git.refs` y `read_mapping`.
- `queries.py:98` vuelve a llamar a `proposals.findings` una vez más por proposal para construir `status.findings`.
- Sonda: 114 llamadas a git con 3 tasks; 730 con 10; 4.030 con 25; 10.030 con 40. Tiempo: 1,76 / 11,43 / 62,33 / 171,16 s.

El plan acierta al señalar que `findings` se llama por task (§4), pero no extrae la consecuencia: como `findings` recorre todas las tasks, el coste es O(tasks²), no O(tasks × refs). Los refs añaden un factor, pero el dominante es el bucle anidado. Además, el coste se multiplica por el número de proposals y por el número de refs históricos de cada task.

**Impacto.** A 10 tasks el ciclo ya supera los 10 s. A 40 tasks, un ciclo de 171 s mantiene la CPU ocupada de forma continua y la vista permanentemente desactualizada. Con 100 tasks en una proposal, la extrapolación cuadrática da 18–20 minutos por ciclo. El "refresco automático" deja de ser un monitor y pasa a ser una carga.

**Recomendación.**

1. Ejecutar S2 antes que cualquier otra tarea de F0 y con el tamaño real del producto; publicar la tabla de latencia y el número de llamadas a git.
2. No fijar 10 s como valor por defecto hasta que S2 demuestre que el ciclo cabe. Si el producto real tiene 20–40 tasks, el valor por defecto debe ser al menos el ciclo medido más un margen.
3. Pedir al harness una operación de resumen que calcule `findings` una sola vez, o un `status` con caché por commit. Es la vía que evita duplicar reglas.
4. Si se opta por leer git por cuenta propia (R1, plan B), presupuestar la duplicación de semántica y los tests de equivalencia; no presentarlo como un simple "+3–5 jornadas" sin incluir el mantenimiento.

#### A-02 · A16 y E19 no demuestran la frescura que prometen

**Evidencia.** A16 dice: "Intervalo por defecto de 10 s y configurable; nunca dos ciclos solapados". El plan §9.1 aclara que el siguiente ciclo empieza al terminar el anterior si este dura más. Por tanto, A16 se cumple con un ciclo de 171 s: el intervalo configurado es 10 s y no hay solapamiento. E19 pide latencia con 10/40/100 tasks, pero no exige que el ciclo quepa en el intervalo ni define el tamaño objetivo del producto.

**Impacto.** Un criterio de aceptación que puede pasar mientras el producto es inutilizable no protege al usuario. La barra de estado mostraría "desactualizada" casi siempre, pero el criterio seguiría en verde.

**Recomendación.** Añadir a A16: "para el tamaño de producto declarado como objetivo, el ciclo completo termina dentro del intervalo, o la vista declara explícitamente la frescura real". E19 debe incluir proposals y tasks, y medir el ciclo completo, no solo la función `status`. Si el tamaño objetivo no se puede fijar, A16 debe ser condicional y la decisión debe quedar en D1/D2 o en una nueva D4.

#### A-03 · Clasificación C inflada y versionado incompleto

**Evidencia.**

- `docs/workflow.md:134` documenta `status` con las claves `product`, `proposal/task/repo`, `harness`, `spec_modules`, `tasks`, `operations`, `actions`, `recommended` y `findings`. No documenta la forma de `tasks[]`, ni `sprints`, ni `ready_to_test`, ni `implicit`, ni `operations[].pending/blocker`, ni la forma de `findings[]`.
- `queries.py:56,107` devuelve `sprints`; `queries.py:21-43` lo calcula; `data-model.md` §4.3 documenta el artefacto `sprints` de la proposal, no la respuesta de `status`.
- El plan §3 marca `status.sprints[]`, `ready_to_test` e `implicit` como C; §9.4 los valida como claves obligatorias del contrato.
- `version.py:20-32` devuelve `{version, local_changes}`. `queries.py:100-104` compara `recorded` y `executed` por `version`, no por commit. Un cambio commiteado del harness con la misma versión `0.1.0` no produce `version_changed`.

**Impacto.** El test de contrato no detecta la desaparición de un campo que el contrato no promete; y el visor puede creer que habla con el harness auditado cuando en realidad ejecuta otro commit con la misma versión. Esto socava la mitigación central de R2/R10.

**Recomendación.** Reclasificar como I (o D si se adopta el JSON capturado como contrato de facto) los campos no documentados; añadir un golden schema contra un commit fijado; registrar el commit del harness (`git rev-parse HEAD` o el hash de `scripts/workflow.py`) en la instantánea y en el test de contrato; y pedir al harness que documente la forma de `tasks[]`, `sprints[]` y `operations[]` (§12.2 ya lo insinúa, pero no lo concreta).

#### A-04 · Los hallazgos con fase y los de tasks cerradas no llegan a la tarjeta

**Evidencia.**

- `tasks.py:69`: un hallazgo solo se añade a `blockers` si `[definition["id"], repo.name] in finding.get("affected", [])` **y** `not finding.get("phase")`. Los hallazgos con `phase` se omiten siempre.
- `queries.py:79`: `tasks.blockers` solo se ejecuta si el estado no es `cancelled` ni `integrated`; por tanto, un hallazgo que afecta a una task integrada o cancelada no aparece en su fila.
- `queries.py:94-99` construye `status.findings` con todos los hallazgos no cerrados, pero la instantánea de §5.1 no tiene una clave `findings`.
- El plan §3 dice que el "bloqueo registrado" se obtiene de `blockers[]` + `status.findings[]` (`blocks`, `affected`, `phase`), pero §5.3 solo clasifica mensajes de `blockers[]` y no describe qué hacer con un hallazgo que no está en ninguna fila.

**Impacto.** Un hallazgo bloqueante con fase —justo el que afecta a un trabajo concreto— es invisible en el tablero. El usuario ve "todo en orden" mientras el harness tiene un hallazgo bloqueante sin resolver. Es el tipo de falso negativo que el principio de "información verificable" quiere evitar.

**Recomendación.** Añadir `findings` a la instantánea con `id`, `summary`, `blocks`, `phase`, `affected`, `proposal` y `source`; mostrar los hallazgos con fase en una zona global "Hallazgos" o en las tarjetas afectadas con una insignia "fase"; no afirmar que están en `blockers[]`. Añadir E6b: hallazgo con `phase` que no debe aparecer como blocker de la tarjeta pero sí en la zona global. Documentar la semántica de `phase` en §5.3.

#### A-05 · Las confirmaciones de delivery sí dejan registro

**Evidencia.**

- `deliver.py:991-992`: si no es preview y la selección no está confirmada, añade el blocker "Delivery selection requires explicit confirmation before publication".
- `deliver.py:1009-1010`: si falta la confirmación de cierre, añade "Delivery closure requires explicit confirmation of the presented results".
- `deliver.py:1011`: devuelve `state: "blocked"` si hay blockers.
- `cli.py:260-267` (`_operation`): si `result["state"] == "blocked"`, actualiza el registro a `state="blocked"` y lo guarda.
- `storage.py:162-168`: `status.operations` incluye todos los registros no `complete` del producto.
- `docs/workflow.md:9-12`: "A blocked mutation includes an operation ID and `workflow.py resume ID`".

**Impacto.** El plan §1.3 y §13.1 dicen que las confirmaciones de delivery no dejan "ningún registro de espera" y que no son detectables. Es falso para `deliver` sin `--preview`: la operación queda `blocked` y `status.operations` la muestra. La aprobación de integración sin `--approve` sí es invisible, pero la entrega no. El visor perdería una fuente real y el usuario leería una limitación incorrecta.

**Recomendación.** Corregir §1.3 y §13.1: "la aprobación de integración no deja registro; las confirmaciones de delivery sí dejan una operación `blocked`, pero el estado no distingue confirmación de otros blockers salvo por el texto". En §5.4, clasificar `command == "deliver"` + blocker de confirmación como "confirmación de entrega" y mostrar el `operation`/`resume`. Añadir E21. Si se quiere evitar el parseo de texto, pedir al harness un `pending` tipado para delivery (§12.2).

#### A-06 · Reinicios, revisiones y `addresses` no están modelados

**Evidencia.**

- `reference/data-model.md:115-125`: una revisión de proposal registra `review` con `reason`, `actor`, `proposal_changed`, `affected` y `decisions`; una revisión que cambia la proposal reinicia cada task afectada no implementada.
- `reference/data-model.md:222-254`: el reinicio se identifica por producto, proposal, task, repo y revisión, y su registro vive en `restarts/<product>/<proposal>/<task>/<repo>/<revision>.json` del estado local.
- `queries.py:82-83`: la fila de task solo tiene `proposal`, `task`, `repo`, `state`, `commit`, `blockers` y `action`; no hay `review`, `restart` ni `addresses`.
- `proposals.py:99-137`: `addresses` se valida y se guarda en la proposal; no se expone en `status`.
- El plan §5.2 dice que una tarjeta "solo se mueve al cambiar de columna", pero un reinicio puede devolverla de `implementing` a `planned`/`planning`; §5.3 no tiene una marca para explicarlo y §13 no lo menciona.

**Impacto.** El tablero mostrará un retroceso de columna sin contexto. El usuario puede interpretarlo como un error del visor o como un fallo del harness. Tampoco verá que una task nueva "addresses" una task implementada, que es la forma prevista de adaptar trabajo ya cerrado.

**Recomendación.** Añadir a la instantánea un contexto de revisión/reinicio: `review.reason`, `review.actor`, `review.affected`, `restart.previous_commit`, `restart.revision`, `addresses[]`. Leer `restarts/` del estado local es una fuente I; si no se quiere usar en V1, al menos mostrar una insignia "reinicio/revisión" cuando el estado retroceda y enlazar al `propose.yaml`/`review`. Añadir E22 y una limitación explícita si se pospone.

#### A-07 · La no-escritura no cubre el checkout del harness

**Evidencia.**

- En una copia del harness sin `__pycache__` y con la caché de `uv` poblada, `uv run --script scripts/workflow.py --help` creó 25 ficheros `.pyc` en `src/dsdd/__pycache__` y `scripts/__pycache__` (0 antes, 25 después).
- `.gitignore` ignora `__pycache__/`, así que `version.local_changes()` (`git status --porcelain=v1 --untracked-files=all -z`) no lo detecta; el cambio existe en el sistema de ficheros pero no en Git.
- El plan §11 dice "No se escribe en repos ni estado"; A5 compara docs, repos y estado del producto, pero no el checkout del harness.
- El documento previo pide "sin modificar el harness ni los repositorios del producto"; crear `__pycache__` dentro del harness es una modificación del árbol de trabajo, aunque sea ignorada.

**Impacto.** Un requisito de independencia y solo lectura se cumple "en Git" pero no "en disco". En un checkout escribible, el árbol del harness se ensucia sin que `local_changes` lo vea; en un checkout de solo lectura, Python normalmente continúa sin escribir, pero el comportamiento deja de estar garantizado por el plan. También ensucia el checkout que el plan quiere mantener intacto.

**Recomendación.** Lanzar el subproceso con `PYTHONDONTWRITEBYTECODE=1` (y `-B` si se invoca Python directamente). Incluir el checkout del harness en la prueba de no-escritura, o documentar la excepción de `__pycache__` y `uv` cache. A5 debe decir "no se modifica ningún archivo versionado; los artefactos ignorados se documentan y se evitan cuando sea posible".

#### A-14 · Criterios de aceptación: buenos, pero con huecos

**Evidencia.** A4 ("el informe es suficiente para que un agente sin contexto localice la causa") se verifica "dándoselo a una sesión nueva en la auditoría"; en esta auditoría no existe todavía el producto ni el informe, así que no es verificable ahora. A20 es manual y depende de Orca. A22 promete que los tests de contrato fallan si cambia el formato de `status`, de los borradores o de `args`, pero no cubre los campos no contractuales de A-03. No hay criterio para: hallazgos con fase (A-04), confirmaciones de delivery (A-05), reinicios/revisiones (A-06), no-escritura del harness (A-07), escape HTML (A-10) ni operaciones obsoletas (A-12).

**Impacto.** El plan puede declarar F4 cumplida con criterios que no cubren los casos donde el monitor puede mentir. La trazabilidad requisito → criterio queda incompleta.

**Recomendación.** Añadir una matriz de trazabilidad (requisito → fuente → prueba → AC) y los criterios que faltan. Convertir A4 en una prueba futura con un informe de ejemplo y una sesión sin contexto. Marcar A20 como manual con checklist y captura. Añadir AC para hallazgos con fase, delivery bloqueado, reinicio, no-escritura del harness, escape y operaciones obsoletas.

### 3.3 Notas de los hallazgos menores

- **A-08:** el plan §2.7 dice que desde una carpeta común sin Git "no encuentra nada salvo con `--root`". `workspace.py:151-195` incluye `products.json` en los candidatos y acepta el producto si `product.root.is_relative_to(cwd)`; un producto ya registrado por `setup` se descubre desde la carpeta común. La frase es cierta solo con un estado nuevo. Hay un segundo matiz: la detección de §6.2 comprueba `product.yaml` en el árbol de trabajo, pero luego lo lee de la rama de integración; el harness hace fallback al árbol si la rama no lo tiene (`workspace.py:170-178`). Un `product.yaml` solo en el árbol puede ser un candidato válido y leerse de forma distinta. La recomendación es reutilizar `workspace.discover` o replicar su registro y su lógica de rama; si el visor implementa su propia detección, añadir un test con un producto registrado y otro con el manifiesto solo en el árbol.
- **A-09:** `tasks.py:45-46` devuelve `("cancelled", None)`; la sonda con `planning` devolvió un commit válido y `git cat-file -e <commit>:docs/plans/p/T02/plan.yaml` falló con 128. El plan §5.7 dice "`commit == null` (task `pending`) significa sin plan", lo que induce a leer el plan en `planning` y a mostrar una advertencia parcial en cada ciclo. Decidir por `state`, no por `commit`; en `draft`, `completed_phases` puede no existir y el plan no está cerrado.
- **A-10:** los textos de títulos, blockers, hallazgos y preguntas pueden contener `<`, `&`, `"` o `<script>`; el plan §11 solo habla de red. Renderizar con `textContent`/DOM, no con `innerHTML`; si se embebe la instantánea en un `<script>`, escapar `<` o servirla por `fetch`; añadir CSP y `X-Content-Type-Options: nosniff`; probar con un título malicioso.
- **A-11:** `scripts/workflow.py:2-6` declara `dependencies = ["PyYAML==6.0.3"]`; `uv run --script` resuelve esa dependencia. En frío, sin caché, puede necesitar red; también puede descargar un intérprete si no está. Usar `--offline` después de un warm-up documentado o un venv propio; documentar el arranque en frío en A21/A23.
- **A-12:** `queries.py:90-92` no devuelve `updated`; `storage.py:162-168` no purga; `cli.py:260-267` solo limpia `pending` cuando la misma operación termina bien. Una pregunta de una operación abandonada puede quedarse como "decisión del usuario" para siempre. Leer `updated` del registro (que el visor ya abre para asociar), mostrar edad y marcar "posiblemente obsoleta"; cruzar con `status.actions`/`recommended`.
- **A-13:** `status` con un `plan.yaml` malformado sale con código 2 y un error de parseo; §9.1 lo reintenta cada ciclo. Distinguir errores transitorios (concurrencia, fichero temporal) de permanentes (YAML inválido, exit 2/3 estable); aplicar backoff o reintento manual a los permanentes. La prueba E15 debería cubrir ambos.
- **A-15:** F0 incluye S1 (pestaña de Orca), S2 (latencia 10/40/100 con 5+ hallazgos), S3 (scroll en terminal), S4 (detección en productos reales), S5 (estados de deliver) y S6 (concurrencia), todo en 1–2 jornadas. F1 incluye detección, `status`, adaptadores D/I, modelo, instantánea, clasificación, fixtures y tests de contrato/no-escritura (E0–E8, E12–E14, E18, E20) en 3–6. Son 14 escenarios y unos rangos optimistas; separar S2 como primer entregable y reestimar tras S2/S4; incluir la alternativa de lector propio en el total, no solo en R1.
- **A-16:** `proposals.py:18` fija `TASK = r"T\d{2}"`; `proposals.py:99` valida. El máximo por proposal es 100 (T00–T99); `T01…T100` falla. E19 debe decir T00–T99 y repartir 100 tasks en varias proposals; el coste de `status` es por proposal, así que la distribución cambia el resultado.
- **A-17:** §5.2 ordena proposals por `opened` y tasks por `priority` descendente; `propose.yaml` tiene ambos (`proposals.py:111,472`), pero §3 no los lista como fuentes. Añadirlos a la tabla y a la procedencia; probar el orden con prioridades y fechas.
- **A-18:** `status.operations[].command` es el subcomando (`queries.py:90-92`; `storage.py:144-146` guarda `args`). La instantánea §5.1 usa `command` sin aclarar si es la línea completa. Definir `subcommand` + `args` o `command` como línea completa; `pending_role` (`agents.py:89`) no está en `status`, así que para mostrar el rol de `waiting-role` hay que leer el registro.
- **A-19:** §13.7 excluye multiproducto, coherente con el documento previo; §6.2 lo trata como error explicativo. La redacción de §2.7 ("con varios productos, el harness bloquea") sugiere un bloqueo universal que no existe cuando se pasa `--root`. Aclarar "un producto por instancia; varios candidatos → error explicativo". `queries.py:105` devuelve `product.name`, no la raíz; §5.1 ya usa `name` + `docs_root`, así que solo hay que documentarlo.

---

## 4. Evaluación por dimensión

### 4.1 Fuentes y viabilidad

Las fuentes C/D alcanzan para V1: `status` da identidad, estado, commit, blockers y acción; `propose.yaml` da título, `opened`, `priority` y `depends_on`; `plan.yaml` da fases y `completed_phases`; el estado local da borradores y operaciones. La conclusión de §3 ("la primera entrega es viable con las fuentes C y D completas") es correcta en cuanto a disponibilidad. El problema no es que falten fuentes, sino que algunas se etiquetan como C sin estarlo (A-03) y que los adaptadores I no cubren hallazgos/reinicios (A-04/A-06).

### 4.2 Rendimiento y refresco

La medición independiente confirma que el plan se queda corto: 2,13 s con 3 tasks es solo el principio. A 10 tasks el ciclo supera el intervalo; a 40, lo multiplica por 17. El plan lo reconoce como riesgo R1 y lo mete en S2, pero al mismo tiempo fija 10 s en A16 y E19 sin un gate. La conclusión práctica es: **S2 primero, A16 condicional, y el intervalo por defecto derivado de la medición, no al revés.**

### 4.3 Estados, cancelaciones y operaciones

La lectura de estados es correcta: `pending` sin rama, `planning` con rama sin plan, `draft`/`planned`/`implementing`/`implemented` desde `plan.yaml`, `integrated` cuando la integración está aprobada, `cancelled` con commit `null`. Las tasks canceladas siguen siendo filas hasta el deliver y no cuentan como integradas en `ready_to_test`. La asociación de operaciones a task es viable para `plan`, `implement`, `finding` e `integrate --approve`; `review` no está en la lista y las confirmaciones de delivery quedan fuera (A-05/A-06). La falta de edad de las operaciones es un riesgo de honestidad (A-12).

### 4.4 Hallazgos y reinicios

El plan acierta al separar dependencia, bloqueo registrado y espera; la coincidencia exacta de mensajes es una buena defensa. Pero la fuente de hallazgos no se agota en `blockers[]`: `status.findings` existe, incluye los hallazgos con fase y los de tasks cerradas, y la instantánea no lo recoge (A-04). Los reinicios y las revisiones cambian el estado de las tasks y no tienen superficie (A-06). Sin estas dos piezas, el tablero puede mostrar "sin bloqueos" cuando el harness tiene un hallazgo bloqueante o una task reiniciada.

### 4.5 Seguridad y privacidad

La decisión de escuchar solo en `127.0.0.1`, solo `GET`, sin CORS y con validación de `Host`/`Origin` es correcta para un monitor sin acciones. Falta la capa de salida: escape de HTML/JS, CSP y `nosniff` (A-10). También falta acotar la escritura del subproceso (`__pycache__`) y del cache de `uv` (A-07/A-11). El texto de blockers, hallazgos y preguntas puede contener información sensible del cliente; la promesa de que no sale del bucle local es correcta, pero debe incluir la ausencia de telemetría y de red en régimen normal.

### 4.6 Instalación, Docker y red

La recomendación nativa con `uv` es razonable: evita los montajes de Docker, mantiene las rutas absolutas del manifiesto y del estado, y reutiliza el Python del harness. Docker se difiere con buen criterio. El punto débil es el "sin red": `uv run --script` resuelve `PyYAML==6.0.3` y puede necesitar caché/red en frío (A-11). Documentar `uv tool install --editable` + `uv run --offline` tras un warm-up, o usar un venv propio, y probar en una caché limpia.

### 4.7 Interfaz terminal frente a web (D1) y empaquetado (D2)

La recomendación A (web local) es defendible para el requisito de scroll bidimensional, tarjetas con texto completo y adaptación al ancho; la alternativa TUI sigue siendo válida si S1 falla. El plan acierta al dejar D1/D2 abiertas y al separar el núcleo de la interfaz. El único reparo es que A20 es una verificación manual dependiente de Orca; debe tener checklist y captura, y no puede ser el único criterio de la vista.

### 4.8 Pruebas y aceptación

La estrategia de §10 es la mejor parte del plan: harness real como constructor, fixtures aislados, tests de contrato, no-escritura, servicio y DOM. Los huecos son de alcance: la no-escritura no incluye el harness (A-07), el contrato no cubre los campos no documentados (A-03), y faltan escenarios para fase, reinicio, delivery bloqueado, escape y operaciones obsoletas (A-14). Con esos añadidos, la base es sólida.

### 4.9 Estimaciones

10–20 jornadas es un rango plausible para un producto de este tamaño si S2 no descubre un problema grave; con la latencia medida, el riesgo de que F1/F2/F3 se alarguen es alto. F0 en 1–2 jornadas para seis spikes es especialmente optimista. La recomendación es convertir S2 en el primer entregable, reestimar después y añadir una línea de contingencia para el lector propio (+3–5) al total, no solo a R1.

### 4.10 Datos no inventados

El principio de "nunca se rellena por inferencia" se cumple en las partes críticas: la clasificación de blockers degrada a "sin clasificar"; la fase actual solo se muestra en `implementing` con plan legible; la asociación operación-task exige acreditación; y el grupo implícito de sprint se etiqueta como tal. Los puntos donde la inferencia podría colarse son el orden por `opened`/`priority` sin fuente declarada (A-17), la etiqueta de sprint de una task que no aparezca en `status.sprints` (hoy `sprint_groups` exige cubrir todas, así que no ocurre, pero conviene probarlo) y la interpretación del blocker de delivery como confirmación (A-05). En todos ellos la salida correcta es `null` + advertencia, no un valor supuesto.

---

## 5. Afirmaciones del plan verificadas como correctas

| # | Afirmación del plan | Evidencia | Veredicto |
| --- | --- | --- | --- |
| 1 | `status` es de solo lectura y no crea operación | `cli.py:134-139,233-234`; `_run` despacha antes de `store.start` | Correcto |
| 2 | La fila de task es `{proposal, task, repo, state, commit, blockers[{message, actor}], action?}` | `queries.py:82-88` | Correcto |
| 3 | `blockers[].actor` es siempre `product.actor` | `queries.py:83` | Correcto |
| 4 | La dependencia se muestra como `"<X> must be implemented in <repo>"` | `tasks.py:61-64` | Correcto |
| 5 | El blocker de hallazgo es `"<ID>: <summary>"` y solo si afecta y no tiene fase | `tasks.py:66-70` | Correcto (la omisión de fase es A-04) |
| 6 | `status.findings` excluye decisiones cerradas | `queries.py:96-99` | Correcto |
| 7 | Los borradores viven en `drafts/<clave>/<ref>.json`, con `clave = digest(str(root))[:24]`, y no se borran al congelar | `proposals.py:438,473-475`; `workspace.py:41-43`; `storage.py:54-59` | Correcto |
| 8 | Las proposals entregadas se filtran de `status` | `queries.py:51-53`; `proposals.py:82-90` | Correcto |
| 9 | `status.sprints[]` tiene `id`, `implicit`, `tasks[{task,repo,state,commit}]`, `ready_to_test` y `commits`; `ready_to_test` exige todos integrados | `queries.py:21-43,56-64` | Forma correcta; clasificación C incorrecta (A-03) |
| 10 | `integrate` sin `--approve` es solo lectura, devuelve `approval-required` y no crea registro | `cli.py:138`; `tasks.py:1013-1014` | Correcto |
| 11 | `status.operations` solo incluye no `complete`, del producto, ordenadas por `updated` desc | `storage.py:162-168` | Correcto |
| 12 | Códigos de salida 0/2/3/4 | `docs/workflow.md:9-12`; `errors.py`; `cli.py:319-333` | Correcto |
| 13 | `pending` = sin rama; `planning` = rama sin plan; `cancelled` = commit `null` | `tasks.py:43-50` | Correcto (la lectura de plan en `planning` es A-09) |
| 14 | `completed_phases` y los estados `draft`/`planned`/`implementing`/`implemented` vienen de `plan.yaml` | `tasks.py:672,720`; sonda | Correcto |
| 15 | `product.yaml` se lee de la rama de integración, con fallback al árbol de trabajo | `workspace.py:151-178` | Correcto; la detección del plan tiene un matiz (A-08) |
| 16 | `harness.recorded/executed/version_changed` es informativo | `queries.py:100-104`; `version.py` | Correcto; no identifica commit (A-03) |
| 17 | `status` no invoca ningún modelo de IA | `queries.py`; no hay llamada a `agents` en `status` | Correcto |
| 18 | Un `plan.yaml` ilegible produce error de `status` (código 2) | Sonda con YAML malformado | Correcto; el plan lo trata como fallo global, no parcial (A-13) |
| 19 | `finding` e `integrate --approve` son mutaciones y crean operación; `review` también | `cli.py:236-239`; `_read_only` | Correcto; `review` no está en la lista de asociación (A-06) |
| 20 | `waiting-role` es una petición de rol y `pending` una pregunta de agente | `agents.py:89,118-121`; `cli.py:250-256` | Correcto; `pending_role` no se expone en `status` (A-18) |
| 21 | La propuesta se identifica por `propose/<ref>/propose.yaml` con `state: frozen` | `proposals.py:52-58`; `proposals.py:75-79` | Correcto |
| 22 | Las tasks solo aparecen con proposal congelada y siguen hasta el deliver | `proposals.py:75-79`; `queries.py:51-54` | Correcto |
| 23 | `status` agrega todas las proposals no entregadas | `queries.py:52-54` | Correcto |
| 24 | El estado local por defecto es `~/.local/state/dsdd` y se puede cambiar con `--state-dir`/`DSDD_STATE_DIR` | `docs/workflow.md:3-7` | Correcto |

---

## 6. Cuestiones abiertas y decisiones recomendadas

1. **Tamaño objetivo del producto.** ¿Cuántas tasks y proposals tiene el producto real que se va a monitorizar? Sin este dato, A16 y E19 no son verificables. Recomendación: medir 3 productos reales en S4 y fijar un tamaño objetivo explícito.
2. **Intervalo y frescura.** Si S2 confirma 11 s con 10 tasks, ¿se acepta un intervalo de 30–60 s, se cambia el harness o se implementa el lector propio? Recomendación: decidir tras S2, no antes; A16 debe ser condicional.
3. **Alcance de las fuentes internas (D3).** ¿Se aceptan borradores, operaciones, `restarts/` y `findings` del estado local en V1, con degradación, o se dejan para una fase posterior? Recomendación: aceptar borradores y operaciones (ya previsto), y añadir `restarts/` solo si se quiere explicar los retrocesos; en caso contrario, limitación visible.
4. **Confirmaciones de delivery.** ¿Se muestran como "requiere confirmación" leyendo el blocker de `deliver`, o se espera a que el harness exponga un `pending` tipado? Recomendación: mostrarlas ya, con el texto del blocker y el `operation`, y pedir el tipo al harness.
5. **Hallazgos con fase.** ¿Se muestran en una zona global, en las tarjetas afectadas o en ambas? Recomendación: zona global + insignia "fase" en las tarjetas afectadas; no mezclarlos con los blockers de la fila.
6. **Reinicios y revisiones.** ¿Se leen de `restarts/` (fuente I) o se explica solo el cambio de estado? Recomendación: leer `restarts/` si D3 lo permite; si no, una insignia "revisión/reinicio" y un enlace a la proposal.
7. **Operaciones obsoletas.** ¿Se ocultan tras N horas, se marcan como obsoletas o se muestran siempre con edad? Recomendación: mostrar siempre con edad y marcar "posiblemente obsoleta" si la task ya avanzó o si `status.actions` ya no apunta a esa operación.
8. **Escape y CSP.** ¿Se renderiza todo con `textContent` o se permite HTML en algún campo? Recomendación: `textContent` siempre; CSP `default-src 'self'`; ninguna excepción.
9. **Red en frío.** ¿Se permite red en la primera ejecución/instalación? Recomendación: permitirla solo en `uv tool install`/warm-up y usar `--offline` en régimen normal; documentarlo en A21/A23.
10. **Multiproducto.** ¿Se confirma un producto por instancia? Recomendación: sí, y que varios candidatos sean un error explicativo, no una selección. Si en el futuro se quiere multiproducto, será otra decisión de alcance.
11. **Pestaña de Orca (S1).** ¿La persistencia entre reinicios es un requisito o un nice-to-have? Recomendación: nice-to-have; el criterio A20 debe exigir que se abra y funcione, no que persista.
12. **Docker (D2).** ¿Se descarta definitivamente en V1? Recomendación: sí, con la puerta abierta a una imagen posterior; el núcleo no depende de ello.

---

## 7. Anexo: comandos y salidas clave

### 7.1 Sonda de escala

Fixture temporal con `docs`, `server` y `client`, `setup` real, proposal congelada con sprint implícito y N tasks. `status` en proceso, contando `git.run`:

```
Tasks   Llamadas a git   Segundos
3       114              1.755
10      730              11.434
25      4030             62.328
40      10030            171.157
```

La relación es aproximadamente cuadrática: al duplicar tasks, las llamadas se multiplican por ~4 y el tiempo por ~4. La extrapolación a 100 tasks en una proposal es 18–20 minutos; no se midió porque el patrón usado (`T01…T100`) excede `T\d{2}` y habría que rehacer el fixture con T00–T99.

### 7.2 Descubrimiento desde la carpeta común

```
estado nuevo:      Blocked: Cannot discover a DSDD product. Use --root or run setup.
estado registrado: OK <tmp>/docs
```

Confirma que la frase de §2.7 es cierta solo antes del registro (A-08).

### 7.3 `planning` con commit sin plan

```
row: {"proposal":"p","task":"T02","repo":"server","state":"planning",
      "commit":"e40a2e9124697da0cfac10d620b53c2eb676b224", ...}
git cat-file -e <commit>:docs/plans/p/T02/plan.yaml
fatal: path 'docs/plans/p/T02/plan.yaml' does not exist in '<commit>'
```

Confirma A-09.

### 7.4 YAML inválido

```
exit: 2
error: docs/plans/p/T01/plan.yaml: while parsing a flow sequence ...
```

Confirma que un plan ilegible es un fallo global de `status`, no una lectura parcial (A-13).

### 7.5 Bytecode de `uv run --script` en una copia limpia

```
before: 0 .pyc
after:  25 .pyc en src/dsdd/__pycache__ y scripts/__pycache__
```

Confirma A-07.

---

## 8. Conclusión

El plan merece continuar, pero no en el orden que propone. La secuencia correcta es: **S2 (latencia real) → corregir A-01/A-02/A-03/A-07 → decidir A-04/A-05/A-06 → F1**. Si S2 confirma que el ciclo no cabe, el plan debe cambiar el intervalo, el alcance o el lector; no basta con añadir un aviso de "desactualizado". Las correcciones de contrato, hallazgos, reinicios y delivery son de producto, no de redacción: afectan a lo que el usuario verá y a lo que el visor afirmará sobre el estado del trabajo.

Con esas condiciones, la arquitectura de §5 y la estrategia de pruebas de §10 son una base suficiente para V1.
