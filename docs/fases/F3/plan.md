# F3 · DSDD: coherencia, rendimiento y robustez de `snapshot` — plan detallado (v1)

**Fase:** F3 del [plan v4](../../plan-dsdd-visual.md) (§5.3, §5.4, §12.6). **Fecha del detalle:** 5 de diciembre de 2026.
**Estado:** detallado; **sin implementar**. Lo redacta Claude y lo implementa Codex. Por decisión explícita del usuario, el proceso de esta fase es **detalle con Claude y ejecución con Codex, sin auditoría ni validación intermedia** (no hay OpenCode, ni precomprobación obligatoria, ni puerta de OK del §12.3). Consecuencia: al terminar, F3 queda «implementada, no auditada»; el informe no puede declarar «OK» ni «validado», solo `cumple / no cumple / no verificado` con evidencia propia.
**Repo de código:** DSDD, worktree `~/orca/workspaces/DSDD/visual-snapshot`, rama `visual-snapshot`, **continuando sobre F2**. **Repo de evidencia y herramientas:** DSDD-Visual.
**Base:** `38823f6bda615ec8c5628fc6f9bf79bb6c0efc07` (commit de F2, **implementado pero no auditado**; el usuario decidió avanzar sin inventar un OK). Árbol de la worktree limpio en la redacción de este plan.
**Estimación:** 2–4 jornadas (confianza baja; ver §10 si el rendimiento no llega).

---

## 1. Propósito y alcance

F2 deja `consistency` en `{"checked": false}`: cada fuente se lee en su momento y contra refs móviles (F0/S6: 125/179 lecturas mixtas con un `finding` real; truncados y ABA sin detectar). F3 convierte `snapshot` en una lectura **fijada, comprobada y acotada en tiempo**:

1. **Fijar** al inicio de cada intento el SHA de la rama de integración configurada de cada repo (docs incluido) y los refs `refs/heads/dsdd/*` y `refs/dsdd/*`; leer **todo** contra ese estado fijado.
2. **Comprobar** al terminar: recalcular la huella (refs + ficheros de estado) y, si difiere, **reintentar** hasta N veces descartando todo lo leído; si no se estabiliza, emitir con `stable=false`.
3. **Rendimiento:** caché de lecturas **solo dentro del intento** y, si el perfil lo justifica, concurrencia acotada (≤ 8).
4. **Plazo total** con cancelación y recogida de procesos `git` hijos; al agotarse, error de ciclo reintentable, nunca JSON truncado.
5. **Herramienta de medición** y **medición de aceptación de `snapshot` solo** (mezcla E19).

**Fuera de alcance:** el visor (F4+); la medición del ciclo completo (F6); cualquier cambio en `status`, `validate` y los módulos del harness (lista de §2.2). **F3b (optimización de `status`) queda separada** — ver decisión D1.

---

## 2. Restricciones y decisiones

### 2.1 Decisiones de este detalle (no se reabren sin motivo técnico)

| # | Decisión | Motivo |
|---|---|---|
| D1 | **F3b no se hace en F3.** Se deja constancia en el informe («separada, mejora independiente fuera de las fases», §5.5 del plan). `snapshot` no depende de ella; F3-A7 pasa a ser esa constancia. | Tocaría `proposals.py`/`tasks.py`/`queries.py` (fuera de la lista permitida), con riesgo de conflicto con `DSDD-2` y sin necesidad para el piloto. Se puede abrir después como trabajo propio. |
| D2 | **No se modifica ningún módulo del harness.** La fijación y la caché se implementan **dentro de `snapshot`** envolviendo `git.run`, `git.resolve` y `git.refs` durante un intento (ver §4.2). | `proposals.findings`, `tasks.task_status` y `integration_approved` llaman a `repo.head()`, `git.resolve(task_ref)` y `git.refs(prefix)` directamente; reimplementarlos duplicaría reglas (R7 de F2). Interponer en la capa `git` los fija sin tocarlos. |
| D3 | `consistency` pasa a `{"checked": true, "stable": bool, "attempts": int, "attempt_ms": [int…], "changed": [str…]}`. `changed` lista las fuentes que difirieron en el **último** intento (vacía si `stable`). Versión del esquema **sigue en 0** (experimental, sin consumidor hasta F4), declarado en `docs/snapshot.md` («Historial» respecto a `38823f6`). | Compatible con la política de F2; el visor pineará SHA. |
| D4 | `stable` significa **«no se observó cambio entre antes y después»**, no atomicidad. ABA y escrituras entre lecturas que restauran la huella **no** se detectan: se documentan y una prueba lo demuestra (F3-A3). `stable=true` nunca se presenta como coherencia garantizada. | §5.3 del plan. |
| D5 | Flags nuevos de `snapshot`: `--attempts N` (1–10, por defecto **3**) y `--budget SECONDS` (1–600, por defecto **30**), este último plazo total del comando incluidos reintentos. Valor fuera de rango → exit 2. | Necesarios para las pruebas y para que el visor fije su propio timeout (**debe ser > 30 s**; se anota en `hallazgos-para-F4.md`). |
| D6 | Plazo agotado dentro de cualquier intento → `{"error": "...", "exit_code": 5, "code": "cycle-timeout", "retryable": true}`. Antes de **empezar** un reintento: si `elapsed + duración del último intento > budget`, no se reintenta y se emite el último intento con `stable=false` (no es error). | Exit 5 distingue el timeout del exit 3 de descubrimiento; se documenta junto a 2, 3 y 4. |
| D7 | Errores de fuente registrados por un intento **descartado** se descartan con él; solo cuentan los del intento emitido. | Evita errores fantasma de una lectura inestable. |
| D8 | Ficheros `products.json` y `product-branches.json` entran en la huella (como pide el plan), pero **el producto no se redescubre entre intentos** (el descubrimiento ocurre en `cli._run` antes de `snapshot.run`). Un cambio ahí se reporta (`changed`, reintento) pero no cambia la identidad del producto leído; límite documentado. | Mantener `snapshot.run(product, store)` y no tocar el descubrimiento. |
| D9 | La herramienta de medición vive en **`DSDD-Visual/fixtures/measure_snapshot.py`** (reutilizable en F6, fuera de la suite de DSDD). | F0/F1/F2 ya dejan allí sus herramientas; F3 no añade ficheros a DSDD que no sean parte del contrato. |
| D10 | **Concurrencia dirigida por perfil.** El ejecutor con tope 8, plazo y cancelación es obligatorio (lo exigen F3-A4 y §5.4). Se usa para pre-cargar lecturas **solo donde el perfil de S1 muestre beneficio**; si la caché sola cumple F3-A6 con margen, no se añade pre-carga y se registra con los datos. | Evita complejidad sin evidencia. |

### 2.2 Restricciones (heredadas de F2, adaptadas)

| # | Restricción | Motivo |
|---|---|---|
| R1 | **No tocar** el árbol de DSDD `main` (`/Users/igoribanez/Documents/Personal/DSDD`; sus ficheros sin seguimiento `docs/data-model-consolidation-plan.md` y `dsdd/`), ni la worktree `~/orca/workspaces/DSDD/DSDD-2` (rama `simplify-audit`, con ficheros modificados ajenos), ni ramas existentes. El código se cambia **solo** en `visual-snapshot`. Sin ramas ni worktrees nuevas. | Cambios ajenos |
| R2 | **Lista permitida** de ficheros de DSDD: `src/dsdd/snapshot*.py` (incluidos módulos nuevos `snapshot_*.py`), `src/dsdd/cli.py` (**solo** el subparser de `snapshot`, su validación de flags y la llamada a `snapshot.run`), `reference/snapshot-schema.json`, `reference/snapshot-examples/**`, `docs/snapshot.md`, `tests/test_snapshot*.py` y soportes `tests/snapshot_*_support.py`. **Prohibido:** `docs/workflow.md`, `git.py`, `proposals.py`, `tasks.py`, `storage.py`, `queries.py`, `workspace.py`, `publish.py`, y cualquier otro módulo. | Cero cambio de comportamiento en lo existente |
| R3 | **Solo lectura:** `snapshot` no escribe ni crea nada (ni `operations/`, `drafts/`, `locks/`, repos, `__pycache__`); no usa `Store.lock`. La caché es en memoria. | Solo lectura |
| R4 | **Datos reales intactos:** no leer ni escribir `~/.local/state/dsdd`, `~/.cache/dsdd` ni productos reales (FitOS) con `snapshot`. Todo fixture y toda medición en `/private/tmp/dsdd-visual-f3/` con `--root` y `--state-dir` explícitos. Lo único que se hace sobre el estado real es **hashearlo en lectura** antes y después (S0, S8). | Datos reales |
| R5 | **Sin atribución a IA** en código, comentarios, documentos, informes ni commits (autoría `Igor Ibañez`, estilo del historial). | Regla del usuario |
| R6 | **No debilitar ni saltar pruebas.** Las pruebas del harness no se modifican. Las de snapshot de F1/F2 solo cambian donde el contrato cambia a propósito (`consistency`) o donde mockeaban `git.run/resolve/files` y la fijación las rompe (§4.4); **cada cambio se enumera en `g1/tests-modificados.md` con motivo**. Sin dependencias nuevas (solo PyYAML 6.0.3). | Línea base honesta |
| R7 | **Sin aprobación sin evidencia:** lo no demostrado se declara `NO VERIFICADO`. No se escribe `cierre.md` ni se edita `docs/fases/estado.md`: lo hace el coordinador. | Decisión del usuario |

### 2.3 Qué decide Codex sin consultar

Estructura interna (p. ej. `snapshot_reads.py` para fijación/caché/ejecutor y `snapshot_consistency.py` para huella y reintentos), nombres internos, cómo se instrumentan las barreras, forma exacta de los mensajes (dentro del contrato), reparto de commits, nombres de ficheros de evidencia y cualquier ajuste menor. **Devuelve `bloqueado` con preguntas solo** ante contradicción real del plan o un bloqueo de entorno. Toda desviación de §3 se declara en el informe.

---

## 3. Contrato normativo

### 3.1 Salida

```json
"consistency": {"checked": true, "stable": true, "attempts": 1, "attempt_ms": [412], "changed": []}
```

- `attempts` ≥ 1 y ≤ `--attempts`; `attempt_ms` tiene `attempts` enteros (reloj monotónico, de inicio de intento a su comprobación final); `changed` ⊂ etiquetas de fuente: `integration/<repo>`, `refs/<repo>`, `state/products.json`, `state/product-branches.json`, `state/operations`, `state/drafts`.
- `stable=false` ⇒ `attempts == --attempts` **o** se detuvo por plazo según D6; la salida es éxito (exit 0) y **no implica parcialidad**: `components` sigue describiendo errores de lectura. La inestabilidad no es un error.
- `duration_ms` es el total del comando (incluye reintentos); `generated_at` y la edad de operaciones salen del intento emitido (un único `now`).
- El esquema (`reference/snapshot-schema.json`) sustituye `consistency.checked: const false` por la forma anterior (`checked` const `true`, `stable` boolean, `attempts` integer ≥ 1, `attempt_ms` array de integer ≥ 0 con `minItems 1`, `changed` array de string con el enum de etiquetas); invariantes en el validador de pruebas: `len(attempt_ms) == attempts`; `stable` ⇒ `changed == []`; `not stable` ⇒ `changed` no vacío. Actualizar los ejemplos (`valid/`, `partial/`) e **añadir ≥ 3 inválidos** (p. ej. `stable` verdadero con `changed` no vacío; `attempts` ≠ `len(attempt_ms)`; `checked` falso).

### 3.2 Huella

Por intento, una huella con tres partes:

| Parte | Contenido | Cómo se obtiene |
|---|---|---|
| Integración | por repo del manifiesto **incluido docs**: ref completa de `Repo.branch` y su SHA | un único `git for-each-ref --format='%(refname) %(objectname)' refs/heads/dsdd refs/dsdd <ref integración>` por repo (sin duplicar si coincide) |
| Refs DSDD | todos los `refs/heads/dsdd/*` y `refs/dsdd/*` con SHA | misma llamada |
| Estado | `products.json`, `product-branches.json`, `operations/*.json`, `drafts/<key>/*.json`: nombre, tamaño, `mtime_ns` (lista de directorio + `stat`; ausencia válida = vacío) | `os.scandir`/`stat`, sin crear nada |

El HEAD del checkout **no** forma parte de la comparación (F0/S6: la integración avanza sin mover HEAD). Es opcional; si se incluye es informativo y fuera de `changed`.

La huella «antes» **es** la tabla de fijación del intento (una sola pasada); la «después» es una segunda pasada. Coste fijo: 2 llamadas `for-each-ref` por repo.

### 3.3 Reglas de fijación (lo que debe cumplir el envoltorio de `git`)

Durante un intento, y solo durante él (se restaura en `finally`, también ante excepción o cancelación):

1. `git.resolve(path, ref)` con una ref **presente en la tabla** devuelve el SHA fijado **aplicando la semántica original** (pelado `^{commit}` ejecutado sobre el SHA fijado, mediante la ruta cacheable); con una ref **bajo los prefijos fijados** (`refs/heads/dsdd/`, `refs/dsdd/`, la rama de integración) pero **ausente** de la tabla, se comporta como ausente (`None` si `required=False`; `Blocked("Missing commit …")` como el original si `required=True`).
2. `git.refs(path, prefix)` con prefijo bajo los fijados se sirve de la tabla (filtro por prefijo); equivalente al `for-each-ref` original.
3. `git.run(...)` y por tanto `blob`, `files`, `ancestor`, `show` y el pelado de SHA: **caché del intento** con clave `(ruta del repo, argumentos, digest de data, check)`, solo para llamadas cuyos argumentos de revisión son SHA completos.
4. **Estricto:** una resolución por **nombre móvil** fuera de lo fijado (p. ej. `HEAD`, una rama no fijada, un prefijo de refs distinto) lanza `UnpinnedRead` (excepción **no** `DSDDError`) → exit 4 como cualquier error de programación. Es deliberado: una fuga debe verse en pruebas, no producir una lectura sin fijar.
5. Las lecturas de ficheros de estado (`operations`, `drafts`) pasan por una función única de `snapshot` (para que las barreras de prueba y la huella las vean); no usan la caché de git.
6. `_harness()` (versión, `commit`, `dirty_hash` del **checkout del harness**) se calcula **fuera** de los intentos, una vez.

---

## 4. Diseño sugerido y orden de implementación

### 4.1 Orden

**S0 · Admisión (barata).** Reconfirmar que la worktree está en `38823f6`, limpia, e importa `dsdd` desde ella; `git status` y hash de contenido de los ficheros sin seguimiento de `main` y de `DSDD-2`; hash en solo lectura del estado y caché reales; recuento de `/tmp/dsdd-suite-resources-<uid>` (58 entradas conocidas, **no se limpian**). Guardar el conjunto de IDs de las 188 pruebas de F2 (`F2/evidencia/g1/ids-f2.txt`) como referencia. **No se vuelve a ejecutar G1 aquí**: F2 ya la ejecutó sobre este SHA (188 `OK`, evidencia en `F2/evidencia/g1/run-final.txt`); G1 se repite **una vez, al final** (S8).
Sí se ejecutan, para confirmar la base: `python -m unittest tests.test_snapshot tests.test_snapshot_f2 tests.test_snapshot_integration tests.test_snapshot_schema` (≈ 30 s).

**S1 · Perfil de la base.** Con el builder de F2 (`fixtures/build_f2_fixture.py --preset e19`, en `/private/tmp/dsdd-visual-f3/e19`) medir **10 ejecuciones** de `snapshot` sobre `38823f6` y un perfil de llamadas `git` (nº total y distintas, por subcomando, tiempo en `git`). Es la línea base para decidir D10 y para el informe. No es criterio.

**S2 · Contrato.** Esquema, validador, ejemplos (§3.1) antes del código.

**S3 · Fijación y caché** (§3.3): módulo de lecturas con el envoltorio, la tabla, la caché y el contador de llamadas/fallos de caché. Pasar las lecturas de estado por la función única.

**S4 · Huella, reintentos y `consistency`**: bucle de intentos con descarte total, huella antes/después, `changed`, `stable`, `attempt_ms`, regla del plazo D6; flags de CLI.

**S5 · Plazo, cancelación y ejecutor acotado.** Ejecutor con ≤ 8 hilos que usa la `run` original capturada (los hilos nunca llaman al envoltorio), registro de `Popen` vivos, y al vencer el plazo: terminar → matar tras 1 s → `wait` de todos → `cycle-timeout`. Pre-carga solo si S1 lo justifica (D10).

**S6 · Pruebas G2** (§5) junto al código; **S7 · Documentación** (`docs/snapshot.md`: contrato, huella, límites, flags, exit 5, «Historial», «Lecturas no fijadas» sustituido por «Lecturas fijadas y su límite»); **S8 · Medición y cierre** (§6, §7).

### 4.2 Interposición

El envoltorio puede ser un gestor de contexto que sustituye atributos de módulo (`git.run`, `git.resolve`, `git.refs`) y los restaura en `finally`; funciona porque `proposals`, `tasks` y `git.blob` los resuelven por nombre de módulo en cada llamada. Es un proceso CLI de un solo uso, pero **no es seguro para hilos**: por eso los hilos usan las funciones originales capturadas. Si Codex prefiere otro mecanismo con las mismas garantías de §3.3, lo declara.

### 4.3 Perfil esperado (hipótesis para S1, no requisito)

F2 ya calcula `findings` una vez por proposal, pero `tasks.task_status` llama varias veces a `repo.head()` y a `git.resolve` por task (cada una es un proceso `git`, ~15 ms). La caché del intento más la tabla de fijación deberían eliminar la mayor parte; el spike midió 3,6–4,4 s con deduplicación y ~0,6 s con concurrencia (indicios, no promesas).

### 4.4 Pruebas existentes que mockean `git`

`tests/test_snapshot.py` (p. ej. líneas 34, 57–112) y `tests/snapshot_mutation_support.py` (líneas 31 y 69) parchean `git.run`, `git.resolve` y `git.files` con SHA falsos y rutas inexistentes; la tabla de fijación no puede construirse contra ellas. **Previsto y permitido:** una forma explícita de desactivar fijación en esas pruebas unitarias (parámetro interno de `run`, p. ej. `consistency=False`, que **no** es accesible desde la CLI) o adaptar sus helpers; la ruta con fijación se prueba con repos Git reales. Cada cambio a estas pruebas se enumera con motivo (R6).

---

## 5. Pruebas (G2 nuevas: `tests/test_snapshot_consistency.py` y soportes)

Fixtures **reales y temporales** (repos Git en `tempfile`, estado en un directorio temporal, como `tests/test_snapshot_integration.py`); la mutación se hace con `git update-ref`/escritura de ficheros reales, no con mocks de `git`. Una **barrera determinista** es un gancho que el ejecutor/lector invoca antes o después de la lectura k-ésima (o de una lectura nombrada) y que ejecuta la mutación; así el momento es exacto, sin sleeps.

| ID | Prueba | Resultado esperado |
|---|---|---|
| F3-T01 | Estable sin mutación | `attempts == 1`, `stable`, `changed == []`; salida idéntica a F2 salvo `consistency` (comparación campo a campo) |
| F3-T02 | Barrera: avanza la **rama de integración de un repo cuyo HEAD está en otra rama** entre lectura y comprobación, una sola vez | `attempts == 2`, `stable`, el contenido refleja el SHA nuevo |
| F3-T03 | Igual, pero la rama avanza en **cada** intento | `attempts == --attempts`, `stable=false`, `changed` incluye `integration/<repo>`, exit 0, JSON válido contra el esquema |
| F3-T04 | Alta, baja y movimiento de un ref de task y de un ref de finding (`refs/dsdd/findings/…`) | detectado (`changed` con `refs/<repo>`) en cada caso |
| F3-T05 | Escritura, sustitución y borrado de `operations/*.json` y de `drafts/<key>/*.json`; alta de `products.json`/`product-branches.json` | detectado en `state/<…>` |
| F3-T06 | **ABA**: un ref se mueve y vuelve a su SHA original entre antes y después; escritura que restaura tamaño y `mtime_ns` | **no** detectado (`stable=true`); la prueba lo afirma y el nombre/docstring dicen «límite documentado» |
| F3-T07 | Un intento descartado con un error de lectura (JSON de operación truncado que luego se repara) | el error no aparece en la salida emitida (D7) |
| F3-T08 | Plazo: `git` de prueba (script `git` en un `PATH` propio que duerme en un subcomando y luego delega en el real, escribiendo su PID) con `--budget` mínimo | exit 5, `code: cycle-timeout`, `retryable: true`, stdout JSON válido y completo; **ningún PID del script vivo** (`os.kill(pid, 0)`) tras el retorno, comprobado tras un máximo de 2 s |
| F3-T09 | Plazo con hilos: pre-carga de ≥ 8 lecturas lentas en vuelo al vencer | igual que T08 para todos los PID; ningún hilo vivo del ejecutor |
| F3-T10 | D6: el plazo no da para otro intento tras uno inestable | emite el último intento con `stable=false`, no error |
| F3-T11 | Sin caché entre intentos: contar ejecuciones reales de un mismo `git` entre intento 1 y 2 | el intento 2 vuelve a ejecutarlas (la caché no sobrevive) |
| F3-T12 | Sin caché por ref móvil: instrumentar y comprobar que **toda** clave de caché lleva SHA completos en las posiciones de revisión (ninguna `HEAD`, `refs/…` ni nombre de rama) en E-set de los fixtures reales | 0 claves con nombre móvil; `UnpinnedRead` se lanza si se provoca una resolución móvil fuera de lo fijado |
| F3-T13 | Restauración: tras cualquier salida de un intento (éxito, excepción, timeout) `git.run/resolve/refs` son los originales | identidad de objetos |
| F3-T14 | `--attempts` y `--budget` fuera de rango; validación de valores | exit 2, mensaje claro |
| F3-T15 | No escritura (reutilizar la comprobación de F2 con flags nuevas) | sin cambios en repos/estado/`locks/`; sin `__pycache__` |

- **Intermitencia (F3-A1):** los ficheros `test_snapshot_consistency*.py` se ejecutan **3 veces seguidas** y deben dar el mismo resultado. No se repite la suite completa para esto.
- **Mutación de F2:** las pruebas de mutación de F2 (1.121 mutaciones sintéticas) siguen pasando (con la desactivación de §4.4 donde haga falta).
- **G1:** una sola vez, **sola** (sin nada en paralelo), al final de S8: `PYTHONPATH=src <python del .venv de DSDD> -m unittest discover -s tests -v` desde la worktree (≈ 8 min según F2). 0 fallos/errores/saltos nuevos, 0 IDs de F2 perdidos.

---

## 6. Medición de aceptación de `snapshot` solo (F3-A6)

**Herramienta:** `DSDD-Visual/fixtures/measure_snapshot.py` (D9). Lanza `snapshot` como **subproceso** (proceso completo, arranque incluido) con `time.monotonic_ns()`, **n ejecuciones consecutivas sin descartar ninguna**, y guarda un JSONL con una línea por ejecución: índice, duración total, exit, `consistency` completo (incluido `attempt_ms`), y tamaño de salida; más un resumen (mediana, p95 por nearest-rank `ceil(0,95·n)`, máximo, nº > 10 s, fallos/timeouts con su denominador: un fallo cuenta como > 10 s). **Registra condiciones:** máquina, SO, versión de Python y PyYAML, comando exacto, commit de DSDD y `dirty_hash` del checkout (**medir con el árbol limpio y todo commiteado**), parámetros y SHA del generador, y si la caché de SO está caliente. Se invoca con el intérprete del `.venv` de DSDD y `PYTHONDONTWRITEBYTECODE=1`; se anota que **no** incluye el arranque de `uv run --script` (medido en F0).

**Fixture:** el preset `e19` del generador congelado de F0 (`fixtures/build_f2_fixture.py`), construido una vez en `/private/tmp/dsdd-visual-f3/e19`: 2 proposals × 20 tasks, 3–4 en `implementing`, ≥ 1 integrada, implementada, cancelada y un hallazgo bloqueante con fase. El informe cita sus recuentos reales extraídos de la salida. Si el generador no consigue alguna parte, se documenta y se mide igualmente.

**Ejecuciones:** 30 consecutivas en estado estable (criterio) y, opcionales y sin ser requisito, 5 en un fixture 2 × 50 y 10 con caché de SO fría o con una mutación concurrente real. **No** se requieren dos sesiones: eso es F6.

---

## 7. Criterios de aceptación

Cada criterio nombra comando y resultado; la autoverificación la hace Codex y el informe lo dice así.

| ID | Criterio | Verificación | Evidencia |
|---|---|---|---|
| **F3-A1** | **Regresión y estabilidad.** G1 final, sola: pruebas de F2 conservadas (0 IDs perdidos, 0 fallos/errores/saltos nuevos); pruebas nuevas en verde; los ficheros `test_snapshot_consistency*.py` dan el mismo resultado en **3 ejecuciones consecutivas**. Pruebas de F1/F2 modificadas, enumeradas con motivo; ninguna del harness tocada. | G1 una vez; 3 ejecuciones de G2 de consistencia | `g1/run-final.{txt,exit}`, `g1/ids-f3.txt`, `g1/tests-modificados.md`, `g2/run-{1,2,3}.txt` |
| **F3-A2** | **Reintento por rama de integración distinta de HEAD.** T02 y T03 pasan: un avance entre lectura y comprobación reintenta; si persiste en todos los intentos, `stable=false`, exit 0, salida válida. | T02, T03 | `g2/`, `consistencia/barreras.json` |
| **F3-A3** | **Detección y límite documentado.** T04 y T05 detectan alta, baja, movimiento y sustitución de refs y ficheros de estado; T06 demuestra y documenta el límite (ABA, escritura que restaura huella); `docs/snapshot.md` lo enuncia sin afirmar coherencia. | T04–T06 + lectura de la documentación | `g2/`, `consistencia/limites.md` |
| **F3-A4** | **Plazo sin procesos huérfanos.** T08 y T09: al agotar el plazo, ningún `git` hijo vivo comprobado por PID y salida de error de ciclo reintentable (exit 5, `cycle-timeout`), JSON completo; T10 (D6). | T08–T10 | `g2/`, `plazo/pids.json` |
| **F3-A5** | **Sin caché entre intentos ni por ref móvil.** T11, T12 y T13; `grep` de `snapshot*.py` mostrando que no hay caché a nivel de módulo ni persistente. | T11–T13 | `g2/`, `cache/claves.json` |
| **F3-A6** | **Rendimiento (§6).** 30 ejecuciones consecutivas de `snapshot` en E19 limpio: **todas ≤ 10 s y mediana ≤ 8 s**, con resultados crudos, máximo, condiciones (commit, `dirty_hash`) y fixture identificados. Si no se alcanza: no se relaja el criterio; la fase se marca **no cumple por rendimiento** con los datos y se aplica §10. | `measure_snapshot.py` | `medicion/e19-30.jsonl`, `medicion/resumen.json`, `medicion/condiciones.json`, `medicion/perfil-base.md` |
| **F3-A7** | **F3b separada.** Constancia en el informe de D1 y de que `status` y los módulos prohibidos no cambian. | `git diff --stat 38823f6..HEAD` solo con ficheros de R2; `status`/`validate` idénticos antes/después en un fixture | `git/diff-stat.txt`, `git/allowlist.txt` |
| **F3-A8** | **Esquema.** La salida real valida; ≥ 3 inválidos nuevos de `consistency` rechazados por su motivo; ejemplos válidos y parciales actualizados pasan. | pruebas de esquema | `schema/resultados.json` |
| **F3-A9** | **Aislamiento y preservación.** Árbol y ficheros sin seguimiento de `main`, `DSDD-2`, ramas, worktrees, estado y caché reales **idénticos** antes/después (con hash de contenido, no solo nombre y fecha); ningún producto real leído ni escrito; no se crean ramas ni worktrees. | huellas de S0 frente a S8 | `entorno/{antes,despues,comparacion}.txt` |
| **F3-A10** | **Documentación, commits y entregables.** `docs/snapshot.md` completo (§4.1 S7); commits en `visual-snapshot` sin atribución a IA, con `38823f6` como ancestro; árbol limpio; `docs/workflow.md` sin cambios; `informe-implementacion.md` y `hallazgos-para-F4.md` presentes; toda carpeta de evidencia citada existe; manifiesto SHA-256 de los entregables de DSDD-Visual. | `git log`, `git status`, `shasum -a 256 -c`, comprobación de rutas | `git/`, `manifiesto-sha256.txt` |

**Entorno del usuario (no bloquea F3):** siguen `PENDIENTE-USUARIO`, sin darse por resueltos: protocolo manual de S1 (antes de F5), caso real de S4, la integración de la rama en `main` y el posible conflicto de `docs/workflow.md` con `DSDD-2`. La repetición de la medición en una segunda sesión es de F6.

---

## 8. Limitaciones de F2 que F3 hereda (no se corrigen aquí; se declaran)

| Limitación de F2 | Efecto en F3 |
|---|---|
| F2 **implementada pero no auditada**; A4, A5, A7, A9, A10, A13 «no verificado íntegramente» y **A8 «no cumple»** | F3 no revalida F2 ni la da por buena: usa su evidencia solo como referencia de base (S0). El informe de F3 dice que descansa sobre código no auditado. |
| `phases.blocked_by` es `null` si fallan los hallazgos (ampliación sobre el objeto del plan) | No se cambia. Pasa a `hallazgos-para-F4.md`: el visor debe tratar `null` como «desconocido». |
| `phases.ready` no se calcula; sin obsolescencia ni causa de confirmación de `deliver` | Sin cambios (U14, U16). |
| Hallazgo histórico ambiguo conserva `retryable: true` aunque sea estable | Sin cambios. `stable` no lo resuelve; se anota para F4 (el visor no debe reintentar sin límite). |
| Hash de estado/caché de F2 era solo por nombre, tamaño y fecha | F3-A9 hashea el **contenido** (lectura) antes y después. |
| `/tmp/dsdd-suite-resources-<uid>` con 58 entradas sin limpiar | No se limpian (son candados de la suite); se registra el recuento antes y después. |
| Cobertura de F2 parcial (combinaciones de findings, interrupciones reales, refs extra reales) | No se amplía; F3 no la declara cubierta. |

---

## 9. Qué recibe Codex y qué entrega

**Recibe:** este `plan.md`; el [plan v4](../../plan-dsdd-visual.md) (§3.4, §5.3, §5.4, §11 E24, §12.6 F3); `docs/fases/F2/` (`informe-implementacion.md`, `hallazgos-para-F3.md`, `plan.md`); `docs/fases/F0/evidencia/s6/informe.md`; `fixtures/` de DSDD-Visual; la worktree en `38823f6`.

**Hace:** S0–S8 en orden (contrato primero); trabaja solo en la worktree y en `DSDD-Visual/{fixtures,docs/fases/F3}`; aplica R1–R7; ejecuta **cada verificación una vez por iteración salvo lo que el plan manda repetir** (3 × G2 de consistencia; 30 × medición; G1 una sola al final); no pide permiso para trabajo reversible dentro de esos límites.

**Entrega** (en `DSDD-Visual/docs/fases/F3/`):
- `informe-implementacion.md`: resumen; SHA base y final; ficheros cambiados con motivo; por paso S0–S8 los comandos y resultados con enlace a evidencia; tabla F3-A1…A10 con `cumple / no cumple / no verificado / pendiente-usuario` y evidencia; pruebas de F1/F2 modificadas con motivo; perfil de S1 y la decisión D10 con sus datos; desviaciones; cobertura no demostrada; efectos fuera de los repos (`/tmp/dsdd-suite-resources-<uid>`, `/private/tmp/dsdd-visual-f3`). **Sin «OK» ni «validado»**; indica expresamente que no ha habido auditoría.
- `hallazgos-para-F4.md`: timeout mínimo del visor (> `--budget`), significado exacto de `stable`/`changed`/`attempts`, exit 5 y `cycle-timeout`, `blocked_by: null`, `retryable` de ambiguos, límites de ABA.
- `evidencia/` (carpetas citadas en §7; **solo se citan las que existen**), `manifiesto-sha256.txt`.

---

## 10. Si el rendimiento no llega (F3-A6)

Orden de actuación, sin relajar el criterio: (1) revisar el perfil por llamadas aún no deduplicadas y ampliar la caché del intento a lo que se repita con SHA fijados; (2) activar la pre-carga concurrente (D10) para las lecturas dominantes (`plan.yaml` y `findings.yaml` por task, `ls-tree`/`cat-file` por lotes); (3) si aun así falla, **detenerse** y devolver los datos al coordinador (mediana, p95, máximo, perfil) como «no cumple por rendimiento»; el plan §12.6 prevé escalar al usuario con los datos (U15: «si viable»). No se optimiza `status` ni se tocan módulos prohibidos para llegar.

## 11. Estructura de evidencia (solo lo que se crea)

```
DSDD-Visual/docs/fases/F3/
├── plan.md                      # este documento
├── informe-implementacion.md    # Codex
├── hallazgos-para-F4.md         # Codex
├── manifiesto-sha256.txt
└── evidencia/
    ├── entorno/{antes,despues,comparacion}.txt
    ├── git/{log.txt,diff-stat.txt,allowlist.txt}
    ├── g1/{run-final.txt,run-final.exit,ids-f3.txt,tests-modificados.md}
    ├── g2/{run-1.txt,run-2.txt,run-3.txt}
    ├── schema/resultados.json
    ├── consistencia/{barreras.json,limites.md}
    ├── plazo/pids.json
    ├── cache/claves.json
    └── medicion/{perfil-base.md,e19-30.jsonl,resumen.json,condiciones.json}
DSDD-Visual/fixtures/measure_snapshot.py
DSDD (rama visual-snapshot): src/dsdd/snapshot*.py · cli.py (solo snapshot) · reference/snapshot-schema.json
  · reference/snapshot-examples/** · docs/snapshot.md · tests/test_snapshot*.py (+ soportes)
```
