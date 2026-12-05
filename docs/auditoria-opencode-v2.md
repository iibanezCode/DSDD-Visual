# Auditoría independiente del plan DSDD-Visual (v2)

**Fecha:** 5 de diciembre de 2026.
**Objeto:** [`plan-dsdd-visual.md`](plan-dsdd-visual.md) (v2, 482 líneas).
**Antecedentes:** [`auditoria-opencode.md`](auditoria-opencode.md) (auditoría v1, hallazgos A-01 a A-19) y [`history/plan-dsdd-visual-v1.md`](history/plan-dsdd-visual-v1.md).
**Naturaleza:** auditoría de solo lectura. No se ha implementado código del producto, no se ha modificado DSDD y no se ha tocado ningún fichero de DSDD-Visual salvo este informe. Los fixtures se construyeron en `$TMPDIR/dsdd-audit2/` con `PYTHONDONTWRITEBYTECODE=1`; no se escribió en `~/.local/state/dsdd` ni en productos reales.
**Harness examinado:** `/Users/igoribanez/Documents/Personal/DSDD`, commit `8b2a58b5ae3cf92352866833d7c455b54770070e`, versión `0.1.0`, con los cambios sin commitear ya conocidos (`docs/data-model-consolidation-plan.md` y `dsdd/`).
**Entorno de medida:** Apple M3 Pro, 12 núcleos, macOS 27.0.1, SSD, caché caliente, Python 3.15.2 del `.venv` de DSDD, PyYAML 6.0.3.

---

## 1. Resumen y veredicto

**Veredicto: apto con condiciones.** La v2 corrige el error de dirección de la v1 (el visor ya no interpreta formatos internos) y resuelve bien la mayoría de los hallazgos anteriores. El rendimiento medido es real y el objetivo de 10 s es alcanzable con el comando nuevo: reproducí la línea base (5.355 llamadas git, 250 distintas, mediana 83,1 s) y la variante optimizada en proceso (**3,57–3,64 s** con `findings` una vez y deduplicación de git, frente a los 3,9 s del plan). En la mezcla objetivo con 4 tasks en `implementing` la misma variante mide **4,44 s** con 266 llamadas: el objetivo de 10 s se cumple con holgura, pero el presupuesto de diseño de 4 s ya no se cumple sin hilos.

Lo que impide dar el plan por cerrado no es el rendimiento, sino **dos promesas del contrato que hoy no se pueden cumplir con los datos persistidos**:

1. **B-01 (alto):** `kind: confirmation` no es deducible de forma estructural. El registro de operación solo guarda `state` y un `blocker` de texto libre; `confirmation_required` se calcula y se descarta. La única forma de clasificarlo es comparar cadenas, justo lo que §5.2 dice evitar.
2. **B-02 (alto):** si el componente `findings` falla, `tasks` puede seguir en `ok` con `blockers` vacío y el tablero afirmar "sin bloqueos". E17 no define ese comportamiento y el principio "nunca un valor supuesto" queda roto por la puerta de atrás.

Además hay seis hallazgos medios; cuatro de ellos afectan directamente a lo que el visor afirmará: el escenario medido no es el objetivo declarado (0 tasks en `implementing` frente a "3–4 en ejecución"), el orden de proposals no es el que dice el plan, los hallazgos cerrados se emitirían como activos, y "fase actual" no es un concepto de DSDD (`ready_phases` puede ser múltiple). Los otros dos son de alcance: el registro en `_read_only` y el trabajo de harness que F1 no contempla.

Ninguno de estos hallazgos cuestiona la arquitectura. Todos son corregibles en el diseño de F1 y en los criterios de aceptación, y tres de ellos (B-01, B-02, B-07) deberían quedar cerrados antes de escribir el comando.

---

## 2. Medición propia

### 2.1 Método

Para no depender de las cifras del spike construí un fixture propio con el `build_fixture.py` del spike (copia en `$TMPDIR/dsdd-audit2/`), 2 proposals × 20 tasks, y medí con tres instrumentos independientes:

- `measure.py` del spike, 3 ejecuciones de `workflow.py status --json` como proceso, comprobando que nada cambia.
- `profile2.py` (propio): perfil en proceso de `queries.status` con cuatro variantes —línea base; `findings` memoizado por proposal; `+ task_status` memoizado; `+` deduplicación de `git.run` por `(ruta, argumentos, datos)`— y comparación de igualdad del resultado completo entre variantes. La deduplicación se instala después del contador para que el ciclo mida las llamadas realmente ejecutadas (250, no 462).
- Reproducción de las 250 llamadas distintas en serie y con 4/8/12 hilos.

Además construí un segundo fixture con la mezcla del objetivo real: 2 proposals × 20 tasks con **4 tasks en `implementing`** (T07 y T11 de cada proposal, plan de dos fases con solo `skeleton` completada), una integrada, una planificada con hallazgo bloqueante y el resto `pending`.

**Validez de mi medida.** Es un fixture sintético construido por el harness real, con la misma forma que el del spike (mismos repos, mismo agente simulado); reproduce exactamente 5.355 llamadas y 250 distintas, lo que confirma que el objeto medido es el mismo. Los límites son los mismos que el spike declara y añado uno: la varianza entre ejecuciones de la línea base fue **75,6–86,0 s** (±7 % alrededor de la mediana), mayor que el rango de 0,9 s que publica el plan; conviene no interpretar su rango como estabilidad de la máquina. Las variantes optimizadas son monkeypatches en proceso, no una implementación, y la igualdad de resultados se comprobó solo en estos fixtures.

### 2.2 Escenario 2×20 del spike (1 integrada, 1 implementada, 2 planificadas, 36 pendientes; 0 en `implementing`)

| Variante | Medida propia | Cifra del plan | Diferencia |
|---|---:|---:|---|
| `status` actual (3 ejecuciones como proceso + 2 en proceso) | 75,6 / 81,7 / 83,1 / 85,3 / 86,0 s; mediana **83,1 s** | 82,6 s (82,3–83,2) | +0,6 % en mediana; dispersión mayor |
| Llamadas git | **5.355** (250 distintas), 99,6 % del tiempo | 5.355 (250) | idéntico |
| `findings` una vez por proposal | **7,1–8,1 s** | 7,6 s | idéntico |
| `+ task_status` memoizado | 6,5 s | — | — |
| `+` deduplicación total de `git.run` | **3,57 s / 3,64 s** | 3,9 s | −7 % |
| Solo las 250 llamadas, en serie | 3,54 s | 3,9 s | −9 % |
| Solo las 250 llamadas, 4 hilos | 0,93 s | — | — |
| Solo las 250 llamadas, 8 hilos | **0,56 s** | 0,5 s | +12 % |
| Solo las 250 llamadas, 12 hilos | 0,52 s | — | — |

Composición de las 250 llamadas distintas: `ls-tree` 99, `for-each-ref` 81, `rev-parse` 54, `cat-file` 9, `merge-base` 3, `log` 2, `show` 1, `status` 1.

### 2.3 Escenario 2×20 con 4 tasks en `implementing` (la mezcla que el plan llama objetivo)

Fixture propio `fx-impl2`, construido con el mismo agente simulado: 2 proposals × 20 tasks, 4 en `implementing` (T07 y T11 de cada proposal, plan de dos fases con solo `skeleton` completada), 1 integrada, 1 implementada, 2 planificadas y 32 pendientes. `measure.py` confirma los estados: `{integrated: 1, implementing: 4, planned: 2, implemented: 1, pending: 32}`.

| Variante | fx-impl2 (4 en ejecución) | fx-2x20 (spike) | Lectura |
|---|---:|---:|---|
| `status` como proceso (3 ejecuciones) | 86,4 / 93,0 / 93,0 s; mediana **93,0 s** | 81,7 / 83,1 / 85,3 s | +11,8 % en mediana |
| `status` en proceso (línea base del perfil) | 92,2 s | 75,6–86,0 s | — |
| Llamadas git | **5.531** (266 distintas) | 5.355 (250) | +3,3 % llamadas, +16 distintas |
| Coste por llamada | 16,6 ms | 14,1 ms | la máquina fue ~18 % más lenta en esta sesión |
| `findings` una vez por proposal | 8,98 s | 7,1–8,1 s | +18 % (mismo efecto de coste por llamada) |
| `+ task_status` memoizado | 8,24 s | 6,5 s | — |
| `+` deduplicación total de `git.run` | **4,46 s / 4,44 s** | 3,57 s / 3,64 s | **supera el presupuesto de 4 s** en esta sesión |
| Solo las 266 llamadas, en serie | 4,35 s | 3,54 s | — |
| Solo las 266 llamadas, 4 hilos | 1,11 s | 0,93 s | — |
| Solo las 266 llamadas, 8 hilos | 0,58 s | 0,56 s | — |

Composición: `ls-tree` 107, `for-each-ref` 81, `rev-parse` 58, `cat-file` 13, `merge-base` 3, `log` 2, `show` 1, `status` 1.

**Lectura.** La mezcla objetivo añade 176 llamadas (+3,3 %) y 16 llamadas distintas: los planes de las cuatro tasks en ejecución y sus lecturas de estado. El aumento de la línea base (+11,8 %) es sobre todo de la máquina, no del escenario: el coste por llamada pasó de 14,1 a 16,6 ms. Aun así, el dato relevante para el presupuesto es que **con 266 llamadas el ciclo deduplicado mide 4,4 s**, por encima del "≤ 4 s" de §5.4.4; reproyectado al coste por llamada de la sesión anterior daría ~3,75 s. El presupuesto se cumple o no según la máquina, no según el diseño, y el plan no lo dice.

### 2.4 Arranque y costes complementarios

| Medida | Resultado |
|---|---|
| `python scripts/workflow.py --help` (3 ejecuciones) | 0,08–0,11 s |
| `uv run --script --offline scripts/workflow.py --help` en caliente (3) | 0,16–0,28 s |
| `uv run --script` con `PYTHONDONTWRITEBYTECODE=1` sobre copia limpia | **0 ficheros `.pyc`** |
| `uv run --script` sin la variable, misma copia | **25 ficheros `.pyc`** |
| JSON de `status` para 40 tasks | 24.646 bytes |

El coste de arranque no amenaza el ciclo de 10 s: incluso por `uv run --script` son décimas.

### 2.5 Comparación y juicio

Las cifras del plan son reproducibles y la conclusión central es correcta: `status` no cabe en 10 s y el comando nuevo sí. Mi medida confirma además que **la deduplicación completa basta para bajar de 4 s sin hilos en la mezcla del spike** (3,57 s) y se queda en 4,44 s en la mezcla objetivo. Los hilos son una optimización opcional, no una necesidad para el objetivo de 10 s.

Dos matices:

- El margen real no es 4 s frente a 10 s: con la mezcla objetivo son 4,4 s de git más huella (0,15–0,45 s), planes y estado, así que el presupuesto de 4 s de §5.4.4 se queda corto y debería subir a 5 s o declararse dependiente de la máquina. El objetivo duro de 10 s (A17) sigue holgado en ambos casos.
- Línea base y optimizadas se midieron con caché de SO caliente; la varianza de ±7 % entre sesiones y el cambio de 14,1 a 16,6 ms por llamada que observé sugieren que el p95 de A17 debería definirse con más de 5 muestras y con el coste por llamada anotado (B-10). Las comparaciones entre variantes dentro de una misma sesión son sólidas; las absolutas entre sesiones, no.

---

## 3. Disposición de la auditoría v1 (A-01 a A-19)

Criterio: **resuelto** si el plan corrige el problema y la corrección es verificable en el código o con una prueba; **parcial** si la dirección es correcta pero queda un hueco funcional; **no resuelto** si sigue igual.

| ID | Sev. v1 | Disposición v2 | Evidencia propia |
|---|---|---|---|
| A-01 | crítico | **Resuelto.** Medido de nuevo: la latencia es cuadrática y el comando nuevo con `findings` una vez y deduplicación baja a 3,6 s (4,4 s en la mezcla con 4 en ejecución). | `queries.py:79`, `tasks.py:66`, `proposals.py:357-374`; 5.355/250 llamadas; 83,1 s de mediana |
| A-02 | alto | **Resuelto.** A17 exige ciclo completo o frescura declarada; E19 mide escala. Queda el matiz del escenario real (B-03) y del p95 (B-10). | §15 A17; §11 E19 |
| A-03 | alto | **Resuelto.** Contrato único versionado con `harness.commit`; desaparecen las clases C/I. | §5.2 líneas 100-104, 136; `version.py:19-36` permite calcular el commit |
| A-04 | alto | **Resuelto** en lo esencial: `findings` entra en la instantánea y los de fase se acreditan. Huecos nuevos en B-02 (fallo del componente) y B-05 (cerrados). | §5.2 líneas 122-123, 139; §6.3; `tasks.py:62-72` |
| A-05 | alto | **Parcial.** La operación bloqueada existe (confirmado), pero el tipo no se persiste: B-01. | `cli.py:242-266`; `storage.py:142-148`; `deliver.py:992,1010` |
| A-06 | alto | **Resuelto por decisión** (U6): solo etapa actual, documentado como limitación. No se modelan `addresses` ni revisiones, y es aceptable. | §6.9, §14.3, E22 |
| A-07 | alto | **Resuelto y verificado por mí:** con `PYTHONDONTWRITEBYTECODE=1` la copia limpia queda con 0 `.pyc`; sin la variable, 25. | Prueba propia sobre copia de `src/` y `scripts/` |
| A-08 | medio | **Resuelto.** DSDD reutiliza `workspace.discover`; el visor solo enumera candidatos para el diagnóstico. | §5.1, §7.3; `workspace.py:151-195` |
| A-09 | medio | **Resuelto.** Lectura de plan por `state`, no por `commit`. | §6.7 línea 196; `tasks.py:39-50` |
| A-10 | medio | **Resuelto.** `textContent`, CSP, `nosniff`, E27, A23. | §8 línea 242; §15 A23 |
| A-11 | medio | **Parcial, con evidencia favorable.** `uv run --script --offline` funciona en caliente en 0,16–0,28 s; falta la prueba en frío que exige A25. | Medida propia; §9 línea 249 |
| A-12 | medio | **Resuelto.** `updated` UTC y orden por antigüedad; `age_s`/`stale` y zona de obsoletas. | `storage.py:61-62,162-168`; §6.4, E23, A14 |
| A-13 | medio | **Resuelto.** Errores estructurados con `retryable`, backoff para permanentes y reintento para transitorios. La clasificación no depende del código de salida, que no basta (`CandidateAdvanced` es `Blocked`). | §5.2 línea 142; §7.1; `deliver.py:1111-1112`; `errors.py` |
| A-14 | medio | **Resuelto.** Matriz de trazabilidad completa y A4 con procedimiento verificable. | §11 líneas 300-313; §15 A4 |
| A-15 | medio | **Parcial.** Reestimación razonable (11–21), pero F1 no incluye el trabajo de harness que revelan B-01/B-06 (persistir causa, bloqueos estructurados): B-11. | §12; B-11 |
| A-16 | bajo | **Resuelto.** E19 exige T00–T99 y varias proposals. | §11 línea 288; `proposals.py:18,99` |
| A-17 | bajo | **Parcial.** DSDD emite el orden, pero la regla descrita ("manifiesto → `opened` → ID") es falsa: el orden es alfabético por ref. B-04. | `proposals.py:75-79`; `git.py:77-80`; sonda |
| A-18 | bajo | **Resuelto.** `subcommand` + `line`, y el registro permite además `pending_role`. | §5.2 línea 124; `storage.py:144-146`; `agents.py:89` |
| A-19 | info | **Resuelto.** `product.name` y `product.root` separados; un producto por instancia. | §5.2 línea 103; `queries.py:105` |

**Balance:** 15 resueltos, 4 parciales (A-05, A-11, A-15, A-17), 0 no resueltos. Los parciales son de alcance, no de dirección.

---

## 4. Hallazgos nuevos

Severidad: **crítico** (impide el piloto), **alto** (afecta a la verdad de lo que se muestra o a un requisito del usuario), **medio** (afecta a criterios, orden o alcance), **bajo** (precisión o coste), **info**.

### B-01 · `kind: confirmation` no se puede deducir de los registros persistidos · alto

**Sección:** §5.2 línea 140, §6.4, A13, E21 (y cierre de A-05).

**Evidencia.** El registro de operación bloqueada guarda solo `state="blocked"` y un `blocker` de texto: `cli.py:242-266` hace `record.update(state="blocked", blocker=str(error))` o `"; ".join(result.get("blockers", []))`. `storage.py:142-148` fija los campos persistidos (`id, command, args, cwd, product, updated, state, steps, answers`). `deliver.py:1017-1019` calcula `confirmation_required` y `closure_confirmation_required`, y `_operation` los descarta. Los dos casos de confirmación producen prosa (`deliver.py:992` y `1010`), y los otros dos lanzan `Blocked` con mensajes distintos (`deliver.py:941` y `1003`).

**Consecuencia.** `snapshot` solo puede clasificar `confirmation` comparando el texto del blocker con las cadenas del código, que es exactamente el "parseo" que §5.2 promete no hacer. Un cambio de redacción en `deliver` degrada la clasificación a `blocked` sin que falle ningún test de contrato ni de equivalencia. La zona "Requiere atención" dejaría de distinguir la confirmación de entrega, que es el único caso de confirmación explícita que el piloto separa de una pregunta.

**Recomendación.** Persistir una causa estructurada al bloquear (por ejemplo `blocked_reason: "delivery-selection" | "delivery-closure" | null` en el registro), escrita desde `deliver`/`_operation`, con `null` para registros antiguos. Es un cambio de comportamiento del harness, no solo de lectura: debe figurar en F1 y en la estimación (B-11). Mientras no exista, E21 debe comparar `kind` y fallar si depende del texto.

### B-02 · Un fallo de `findings` produce un tablero "sin bloqueos" falso · alto

**Sección:** §5.2 (componentes), §7.2, E17, A20.

**Evidencia.** `tasks.blockers` calcula los bloqueos llamando a `proposals.findings` en cada task (`tasks.py:58-72`), y `findings` lanza `Blocked` si un ID histórico es ambiguo (`proposals.py:357-374`). En `status` eso hace fallar la consulta entera (`queries.py:79`, sin captura). En el `snapshot` propuesto, `tasks` (estado, commit, acción) no depende de `findings`: si `findings` se declara componente independiente y falla, `tasks.ok` puede seguir en `true` con `blockers: []`.

**Consecuencia.** El tablero afirmaría "sin bloqueos" para tasks que sí tienen un hallazgo bloqueante, precisamente el escenario que la auditoría v1 señaló en A-04. `components.findings.ok=false` no basta si la tarjeta no lo refleja; y "nunca un valor supuesto" exige que la ausencia de datos no se presente como ausencia de bloqueos.

**Recomendación.** Declarar `findings` prerrequisito de `blockers`: si falla, `tasks` no puede quedar `ok` con blockers vacíos; emitir `tasks[].blockers: null` + `blockers_incomplete: true`, o marcar `tasks.ok=false` y conservar la vista anterior para esa zona (§7.2). E17 debe afirmar explícitamente que no se muestra "sin avisos" cuando el componente falló.

### B-03 · El escenario medido no es el objetivo declarado: 0 tasks en `implementing` · medio

**Sección:** §3.1, §5.4.4, §11 E19, A17.

**Evidencia.** Mi reproducción del fixture del spike da `{integrated: 1, planned: 2, implemented: 1, pending: 36}` y **0 en `implementing`**. El README del spike lo reconoce ("4 tasks fuera de `pending`"), pero lo etiqueta como "3–4 en ejecución", y el plan repite la etiqueta en §3.1 ("objetivo"), §5.4 y A17/E19. De esas cuatro tasks, ninguna está ejecutando: una está integrada, una implementada y dos planificadas.

**Consecuencia.** La cifra de 82,6 s y la de 3,6 s no corresponden al escenario con el que se aceptará el producto. En mi fixture con 4 en ejecución el coste sube a 5.531 llamadas (266 distintas) y la variante deduplicada mide **4,44 s**, por encima del presupuesto de 4 s de §5.4.4 (aunque lejos del objetivo de 10 s). El aumento de la línea base (+11,8 %) se explica sobre todo por la máquina, no por la mezcla (el coste por llamada pasó de 14,1 a 16,6 ms), pero el presupuesto se decide con el número de llamadas distintas, y ese sí crece con el escenario: 250 → 266.

**Recomendación.** Fijar la mezcla exacta de E19/A17 (por ejemplo, 2×20 con 3–4 en `implementing`, 1 integrada, 1 con hallazgo bloqueante, 1 cancelada) y volver a medir la línea base y la variante optimizada sobre ella. Con 266 llamadas el presupuesto de 4 s no se sostiene; subirlo a 5 s o admitir concurrencia (los hilos dejan el ciclo en 0,58 s) para ese escenario. El objetivo de 10 s no cambia.

### B-04 · El orden de proposals no es "manifiesto → `opened` → ID" · medio

**Sección:** §5.2 línea 135, §6.1, A17.

**Evidencia.** `all_frozen` construye la lista con `git.files(..., "propose")` (`proposals.py:75-79`), que es `git ls-tree` en orden alfabético de ruta (`git.py:77-80`). `opened` se escribe pero nunca se lee para ordenar (`proposals.py:472`). Sonda propia con dos proposals congeladas: `zeta` con `opened: 2026-01-01` y `alpha` con `opened: 2026-12-01` producen el orden `['alpha', 'zeta']` en `status.tasks` y `status.sprints`.

**Consecuencia.** El contrato promete un orden que DSDD no produce. No rompe A9 (el orden es estable), pero el visor y los tests de contrato se escribirían contra una regla falsa; y "aperturas" quedaría ordenada por nombre de fichero si no se especifica.

**Recomendación.** O bien ordenar explícitamente por `opened` y luego ID en el `snapshot` (DSDD puede: tiene ambos datos), o bien declarar el orden alfabético como el real y retirar la mención a `opened`. Añadir una prueba con fechas invertidas.

### B-05 · Los hallazgos cerrados se emitirían como activos · medio

**Sección:** §5.2 líneas 122-123, §6.3, A11.

**Evidencia.** `proposals.findings` devuelve todos los hallazgos históricos sin mirar las decisiones (`proposals.py:357-374`). El filtro por `decisions` (excluyendo `deferred`/`postponed`) está en `queries.status` (`queries.py:96-99`) y en `tasks.blockers` (`tasks.py:62-63`), no en la fuente. El esquema de §5.2 no tiene campo de cerrado/resuelto: solo `summary`, `blocking`, `phase`, `affected`.

**Consecuencia.** La zona global "Hallazgos" mostraría hallazgos ya resueltos como si siguieran abiertos, y `phase_findings` podría marcar una tarjeta con un hallazgo cerrado. Es una forma de inventar estado, en dirección contraria a la que el plan quiere evitar.

**Recomendación.** Aplicar la misma regla de `decisions` al construir `findings` y emitir `resolved: true/false` (o excluir los cerrados y documentarlo). E6b debe incluir un hallazgo cerrado.

### B-06 · "Fase actual" no es un concepto de DSDD: puede haber varias fases listas · medio

**Sección:** §5.2 línea 120 (`phases.current`), §6.7, A16, E20.

**Evidencia.** `implement` calcula `ready_phases` como lista: añade todas las fases sin completar que no tienen impedimento (`tasks.py:768-791`), y las completa todas en la misma operación (`tasks.py:856-861`). La fase "actual" no existe como dato; existe `completed_phases` y un conjunto de fases listas.

**Consecuencia.** `phases.current` obliga a elegir una cuando hay dos o más listas, que es inferencia prohibida por §5.2. A16 ("fase actual solo en `implementing` con plan legible") no es evaluable en ese caso, y la tarjeta mostraría una fase que quizá no es la que se está trabajando.

**Recomendación.** Emitir `phases.ready: ["skeleton", "tests"]` (lista, posiblemente vacía) y mostrar "listas: skeleton, tests"; usar `current` solo si `ready` tiene exactamente un elemento, o retirarlo. Añadir a E20 un plan con dos fases listas.

### B-07 · `snapshot` debe registrarse en `_read_only` o escribe en el estado · medio

**Sección:** §4, §5.1, A5.

**Evidencia.** `_read_only` (`cli.py:134-139`) enumera los comandos que se despachan sin crear operación; cualquier otro pasa por `store.start` y `_operation` (`cli.py:233-266`), que escriben `operations/<id>.json`. El plan no menciona este registro.

**Consecuencia.** Dos variantes, ambas malas: si el subcomando no está en `_dispatch`, `_operation` captura el `Invalid("Unknown operation: snapshot")` (`cli.py:192`, `cli.py:255-256`) y deja un registro **bloqueado** por ciclo; si está pero no se registró en `_read_only`, deja un registro **completo** por ciclo (`cli.py:265`). A 10 s son 8.640 ficheros al día en `~/.local/state/dsdd`, se viola A5 y la zona "Requiere atención" se llena de operaciones del propio visor, que es la fuente que el visor lee. No es un detalle cosmético: rompe el principio de solo lectura y contamina el estado.

**Recomendación.** Incluirlo en la lista de F1 y en A5 ("el directorio de estado, incluido `operations/`, no cambia tras N ciclos"), con una prueba que cuente ficheros antes y después.

### B-08 · La "fecha de último cambio" de un borrador solo existe como mtime · bajo

**Sección:** §5.2 línea 141, §6.5, A12.

**Evidencia.** Sonda propia sobre los borradores: el registro es `{agreement, deltas}`; `agreement` contiene `title`, `objective`, `opened`, `points`, `tasks`, `new_spec_modules`, y no hay `updated`. `opened` es una fecha (`date.today().isoformat()`, `proposals.py:472`). La única marca temporal es el `mtime` del fichero `drafts/<Product.key>/<ref>.json`.

**Consecuencia.** "Fecha de último cambio" se puede mostrar, pero procede del sistema de ficheros, no del dato. Es aceptable si se declara; si no, el visor estaría presentando una inferencia como dato interno.

**Recomendación.** Documentar `mtime` como fuente (y su límite: copia/restauración de estado) o añadir `updated` al escribir el borrador. E1/E1b deben fijar el valor esperado.

### B-09 · La huella de coherencia cuesta ~8–10 llamadas, no ~6, y no cubre los borradores · bajo

**Sección:** §5.3 línea 146.

**Evidencia.** El producto del fixture tiene tres repos en `product.repos` (docs, server, client) y `Product.heads()` recorre todos (`workspace.py:38-39`). Una huella con `docs` HEAD + HEAD por repo + `for-each-ref` de `refs/heads/dsdd/*` y `refs/dsdd/*` por repo son 1 + 3 + 3 + 3 = **10 llamadas** (8 si se excluye docs de los refs). Además la huella no incluye `state/drafts`, que forma parte de la instantánea (`opening`).

**Consecuencia.** El coste por intento está subestimado en un 30–60 % (sigue siendo pequeño: ~0,15 s), y un borrador puede cambiar entre la lectura y la publicación sin que `consistency.stable` lo detecte.

**Recomendación.** Contar exactamente según la implementación y añadir `state/drafts` (lista con mtime) a la huella; ajustar la frase de §5.3.

### B-10 · A17 exige p95 sin definir muestra ni método · bajo

**Sección:** §15 A17, §5.4.4.

**Evidencia.** A17 fija "p95 ≤ 10 s" y "presupuesto ≤ 4 s" sin número de ejecuciones ni condiciones. El spike usó 5 medidas; mis 5 medidas de la línea base dieron 75,6–86,0 s. Con 5 muestras el p95 es esencialmente el máximo.

**Consecuencia.** Un criterio de aceptación que no se puede reproducir ni discutir: dos ejecuciones válidas pueden dar p95 distintos según la carga de la máquina.

**Recomendación.** Fijar N (por ejemplo 20 ciclos), máquina y caché, publicar mediana, p95 y máximo, y exigir que el p95 se calcule sobre ciclos completos (proceso + snapshot + fusión + publicación).

### B-11 · F1 no puede ser solo lectura: el contrato exige cambios de comportamiento del harness · medio

**Sección:** §4, §5.2, §12 F1 (4–8 jornadas).

**Evidencia.** Además de leer, el contrato necesita: persistir la causa del bloqueo de `deliver` (B-01); devolver bloqueos estructurados, porque `tasks.blockers` solo produce cadenas (`tasks.py:58-72`) y la clasificación `dependency|finding|unclassified` no se puede reconstruir sin volver a aplicar la regla; filtrar decisiones (B-05); y decidir `phases.ready` (B-06). Todo eso toca `deliver.py`, `tasks.py`, `cli.py` y el registro de operaciones, no solo un módulo nuevo de lectura.

**Consecuencia.** La estimación de F1 (4–8 jornadas) cubre "comando, fuentes, coherencia, errores, optimizaciones, documentación, tests"; el trabajo anterior es de modelo y de escritura, y no está en la lista. Con R2 (equivalencia) y R9 (aprobación del plan en DSDD), el rango bajo es poco creíble.

**Recomendación.** Añadir a F1 un epígrafe explícito de "cambios en el harness fuera del comando" con su estimación (+1–2 jornadas) y sus pruebas; o reducir el alcance del contrato (por ejemplo, aceptar `blocked` genérico y no prometer `confirmation` en el piloto) y decirlo en §14.

### B-12 · Con 3 intentos, un ciclo inestable supera el presupuesto de 10 s · info

**Sección:** §5.3 (N intentos), §7.1, A17.

**Evidencia.** Cada intento relee la instantánea completa: 3 × 3,6 s ≈ 10,8 s en la mezcla del spike y 3 × 4,4 s ≈ 13,2 s con 266 llamadas, más arranque y publicación, por encima del objetivo de A17. El plan ya prevé que el siguiente ciclo espere y que se muestre "ciclo lento", de modo que el comportamiento es correcto; lo que falta es decirlo en A17.

**Recomendación.** Aclarar que el p95 se mide en condiciones estables (primer intento) y que la inestabilidad concurrente puede producir un ciclo mayor, visible en la barra. Si se quiere un techo duro, reducir el coste por intento reutilizando lecturas entre intentos solo cuando la huella no cambió.

---

## 5. Afirmaciones del plan verificadas como correctas

Estas afirmaciones se comprobaron contra el código o con medida propia y no requieren cambios:

1. **Coste cuadrático y ~97 % en `findings`.** `tasks.blockers` llama a `proposals.findings` por task (`tasks.py:66`), y cada llamada recorre todas las tasks con `repo.head()`, `git.resolve` y dos `for-each-ref` (`proposals.py:357-374`). Mi perfil: 5.355 llamadas, 250 distintas, 99,6 % del tiempo en git.
2. **Cifras del spike.** 82,6 s → 83,1 s de mediana propia; 7,6 s → 7,1–8,1 s; 3,9 s → 3,57–3,64 s; 0,5 s → 0,56 s con 8 hilos. Todas dentro de ±12 %. En la mezcla con 4 en ejecución: 93,0 s, 5.531 llamadas y 266 distintas.
3. **`status` no escribe.** `measure.py` comprobó `unchanged=true` en todas las ejecuciones, también en el fixture con 4 en ejecución.
4. **`findings` una vez basta para bajar de 8 s.** 500 llamadas y 7,1 s; el resto (462 llamadas, 6,5 s) es `task_status` repetido; la deduplicación de git lleva a 250 y 3,6 s, con resultado idéntico al de `status` en este fixture (en la mezcla objetivo: 520 llamadas y 8,98 s, 482 y 8,24 s, 266 y 4,44 s).
5. **La deduplicación y los hilos son seguros en lectura.** `git.run` fija `GIT_OPTIONAL_LOCKS=0`, `GIT_TERMINAL_PROMPT=0` y `GIT_LITERAL_PATHSPECS=1` (`git.py`).
6. **`PYTHONDONTWRITEBYTECODE=1` resuelve A-07.** Copia limpia: 0 `.pyc` con la variable, 25 sin ella. El arranque por `uv run --script --offline` funciona en caliente (0,16–0,28 s).
7. **Los hallazgos de fase no están en `blockers` y sí en `status.findings`.** Filtro por `phase` en `tasks.py:69`; `queries.py:94-99` los recoge. La premisa de A-04 y de §6.3 es correcta.
8. **El orden de tasks es prioridad descendente con empate estable.** `queries.py:69` usa `sorted(..., key=lambda task: -priority)`, que conserva el orden del documento.
9. **La asociación de operaciones es viable con el parser del CLI.** Los `args` guardados son el argv normalizado, con `--json`/`--root`/`--state-dir` delante del subcomando (`cli.py:100-111`); el parser los acepta, así que `parse_args(op["args"])` da `command`, `proposal`, `task` y `repo` sin trucos.
10. **La edad de las operaciones es calculable.** `updated` es ISO con zona UTC (`storage.py:61-62`); `operations()` devuelve las no completas ordenadas por `updated` descendente (`storage.py:162-168`).
11. **Los borradores congelados siguen en disco y hay que filtrarlos.** Tras `propose --freeze`, `drafts/<clave>/<ref>.json` permanece; §5.2 ya ordena descartar congeladas y entregadas.
12. **El comando encaja en la CLI.** `_norm` sube `--json`, `--root` y `--state-dir` al principio (`cli.py:100-111`), así que `--json snapshot ...` es una invocación válida una vez añadido el subparser.

---

## 6. Visor, riesgos y criterios de aceptación

**Visor.** La fusión por componente y la vista anterior de §7.2 son la parte mejor resuelta del plan: distinguen "componente con error" de "alcance desconocido" y evitan presentar datos viejos como vigentes. Las condiciones para que funcione son las de B-02 (un componente que falla no puede dejar otro afirmando normalidad), B-07 (el refresco no escribe) y B-10 (frescura medible). El umbral de 12 h para "obsoleta" es razonable como valor inicial; conviene que sea configurable por producto y que el valor efectivo aparezca en la barra. S1 (pestaña de Orca a ≥ 50 %) sigue sin evidencia y es un gate real de U3: debe ejecutarse en F0, no en F3.

**Riesgos.** R1 está bien identificado y ahora cuantificado: con 266 llamadas el presupuesto de 4 s no se cumple, así que la mitigación "presupuesto 4 s frente a 10 s" necesita el ajuste de B-03. R2 (equivalencia) es el control correcto, pero no se puede cumplir mientras `blockers` sea una lista de cadenas (B-11). R3 cubre la deriva del esquema hacia el visor, no la deriva de los formatos internos que el `snapshot` lee (borradores, registros de operación), que no están documentados en `workflow.md`; el golden de A21 debería incluir esos dos. R4 está honestamente acotado. R6, R7, R10 y R11 tienen mitigación coherente. R5 depende de S1. R9 está bien separado (aprobación del plan en DSDD).

**Criterios de aceptación.** Están bien escritos y son verificables, con dependencias que hay que resolver antes: A5 necesita B-07; A11 necesita B-05; A13 necesita B-01; A16 necesita B-06; A17 necesita B-03 y B-10; y A20 necesita B-02. El resto (A1–A4, A6–A10, A12, A14–A15, A18–A19, A21–A27) es ejecutable tal como está.

---

## 7. Cuestiones abiertas y secuencia recomendada

**Para el usuario**

- **P3 (arreglar también `status`).** Mi medida muestra que memoizar `findings` en `status` baja de 83 s a 7,1–8,1 s, ya por debajo de 10 s. No sustituye al `snapshot` (no hay contrato estructurado ni coherencia), pero es una mejora pequeña y de alto impacto para todas las skills que hoy esperan 80 s. Recomiendo hacerla si el cambio es de una línea, sin ampliar el alcance del piloto.
- **Persistir la causa del bloqueo (B-01).** Es la vía limpia para `confirmation`, pero implica tocar `deliver` y el registro. ¿Se acepta como parte de F1, o el piloto muestra `blocked` genérico y `confirmation` se pospone a F5?
- **Política de degradación (B-02).** ¿Preferimos `tasks.ok=false` y vista anterior cuando `findings` falla, o `blockers: null` con aviso por tarjeta? La segunda es más útil y más difícil.
- **Mezcla exacta de E19/A17 (B-03).** Hay que fijarla por escrito: cuántas en `implementing`, cuántas con hallazgo, cuántas canceladas.
- **Método del p95 (B-10).** N, máquina y condiciones.

**Secuencia recomendada**

1. Cerrar B-01, B-02 y B-07 en el diseño del comando (no son código de producto, son decisiones de contrato y de registro).
2. Corregir §5.2/§6 con B-04, B-05, B-06 y B-08; ajustar §5.3 con B-09.
3. Rehacer E19/A17 con la mezcla objetivo y N fijado (B-03, B-10), y reestimar F1 con el trabajo de harness (B-11).
4. Escribir el plan de implementación de DSDD (P1) con esos cambios ya dentro; después F1.

Con esas correcciones, la v2 es una base sólida para implementar: la separación DSDD/visor es la correcta, el contrato es verificable y el rendimiento deja de ser el riesgo principal.
