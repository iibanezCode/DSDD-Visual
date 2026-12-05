# F2 · DSDD: fuentes derivadas de `snapshot` — plan detallado (v1)

**Fase:** F2 del [plan v4](../../plan-dsdd-visual.md) (§12.6). **Fecha del detalle:** 5 de diciembre de 2026.
**Estado:** detallado; **sin implementar ni validar**. Redactado por Claude (paso 1 del bucle de §12.2). Lo implementa Codex (paso 3) y lo valida OpenCode (paso 4). No hay OK de F2 sin un informe de validación con evidencia (§12.3).
**Repos:** DSDD (rama `visual-snapshot`, **continuando sobre F1**) y DSDD-Visual (herramientas de comparación y evidencia).
**Entrada:** F1 con OK técnico para `4bce55166cc33ab17bde01a1472682f35eaacb7b` ([cierre](../F1/cierre.md), [auditoría de OpenCode](../F1/auditoria-opencode.md), [estado](../estado.md)). Esa validación **no** se extiende a commits posteriores.
**Estimación del plan:** 3–5 jornadas (confianza baja).

---

## 1. Propósito y alcance

F2 completa el contenido de la instantánea: sustituye los `null`/`not-implemented` de F1 por datos calculados y **aísla cada fuente por registro**. Debe cumplir además el hallazgo medio de F1: **datos YAML/JSON bien formados pero mal tipados no pueden abortar la instantánea; producen un error localizado**.

**Dentro de alcance**
1. **Hallazgos** (`findings`): acreditación de fase, resueltos excluidos, hallazgos de tasks integradas o canceladas, estado por proposal.
2. **Bloqueos tipados** por task (`dependency` / `finding`), `blockers_incomplete`, y **acción** (`action`) con su regla de invalidación.
3. **Fases** (`phases`) desde `plan.yaml` por task, y `phase_findings`.
4. **Operaciones** (`operations`): lectura aislada por registro, asociación acreditada a task, tipo, edad.
5. **Aperturas** (`opening`): borradores no congelados ni entregados.
6. **Capa de validación de forma** y **sustitución de la detección por trazas de pila** de F1 (ver §3 y §6) para cumplir F1-V1-02.
7. Esquema, ejemplos, validador de invariantes, documentación y pruebas de lo anterior.
8. Ajustes menores de F1 (F1-V1-01, 03, 04, 05) en §3.

**Fuera de alcance** (límites de fase, no se reabren)
- Coherencia, huella, SHA fijados, reintentos, caché, concurrencia, medición de rendimiento → **F3**. `consistency` sigue siendo exactamente `{"checked": false}`.
- Cualquier cambio en `status`, `validate`, `proposals.py`, `tasks.py`, `storage.py`, `queries.py` u otro módulo del harness: **cero cambios de comportamiento** en lo existente. (La optimización acotada de `status` es F3b opcional.)
- Persistir la causa de un bloqueo de `deliver`, rótulo `confirmation`, umbral o clasificación de obsolescencia, aprobación de integración (decisiones U14, U16, U4).
- Asociación agente↔task (no es fiable; fuera del piloto).
- El visor (F4+).

---

## 2. Autorización, restricciones y decisiones libres

### 2.1 Autorización vigente

El usuario autorizó ejecutar los ciclos secuenciales, avanzar fase a fase tras un OK, trabajar en ramas y worktrees y en trabajo reversible sin nueva aprobación, y no impone tope de iteraciones KO. **No cubre:** integrar la rama en `main`, acciones irreversibles ni la evidencia del entorno del usuario (§14). Consta por comunicación del coordinador.

### 2.2 Restricciones realmente necesarias

| # | Restricción | Motivo |
|---|---|---|
| R1 | **No tocar** el árbol de trabajo de DSDD `main` (`/Users/igoribanez/Documents/Personal/DSDD`; sus ficheros sin seguimiento `docs/data-model-consolidation-plan.md` y `dsdd/`), ni la worktree `~/orca/workspaces/DSDD/DSDD-2` (`simplify-audit`, con `docs/workflow.md`, `reference/roles.md` modificados y `docs/skills-roles-model.md` sin seguimiento), ni ramas existentes. El código se cambia **solo** en la worktree `~/orca/workspaces/DSDD/visual-snapshot` (rama `visual-snapshot`). | Cambios del usuario sin commitear |
| R2 | **Cero cambios de comportamiento** en comandos y módulos existentes. `cli.py` solo puede cambiar la llamada a `snapshot.run` (para pasarle el estado) y ganar líneas; **`docs/workflow.md` no se vuelve a tocar** (ya tiene una fila de F1 y hay un conflicto potencial con `DSDD-2`). | El resto de skills dependen de ello |
| R3 | **`snapshot` no escribe nada**: ni `operations/`, ni `drafts/`, ni locks, ni repos, ni `__pycache__` en el checkout. Leer el estado (operaciones, borradores) **no** debe crear directorios ni usar `Store.lock`. | Solo lectura |
| R4 | **No tocar** `~/.local/state/dsdd`, `~/.cache/dsdd` ni productos reales (FitOS). Todo fixture usa estado temporal. | Datos reales |
| R5 | **Ninguna atribución a IA** en código, comentarios, documentos, informes ni commits (autoría `Igor Ibañez`, estilo del historial). | Regla del usuario |
| R6 | **No debilitar ni saltar pruebas.** Las 158 pruebas del harness no se modifican. Las pruebas de snapshot de F1 solo pueden cambiar donde el contrato cambia **a propósito** (campos que pasan de `null` a calculados), y cada cambio se enumera en el informe con su motivo. Sin dependencias nuevas de ejecución (solo PyYAML 6.0.3). | Línea base honesta |
| R7 | **No duplicar reglas de negocio sin prueba:** donde se reflejen reglas de `tasks.blockers`, `queries.status` o `Store.operations`, el código lo declara y una prueba de equivalencia contra `status` (sobre los mismos fixtures) lo protege. Las reglas que dependen de otros repos y no se pueden verificar contra `status` (p. ej. impedimentos por artefactos de `implement`) **no se reimplementan** (§6.4). | Evitar estados incoherentes |
| R8 | **Sin aprobación sin evidencia:** `NO VERIFICADO` / `PENDIENTE-USUARIO` donde corresponda. | Plan §12.3 |

### 2.3 Decisiones técnicas que Codex resuelve sin consultar

Estructura interna (módulo único o varios `snapshot_*.py`), forma de la capa de validación de forma, nombres internos, formato de los mensajes de error (dentro del contrato), cómo se instrumentan las pruebas de mutación, cómo construir fixtures sintéticos adicionales (hallazgo ambiguo, `plan.yaml` ilegible, registros de operación malformados), orden de implementación dentro de §7 respetando «contrato primero», nombres de ficheros de evidencia, reparto de commits, y cualquier ajuste menor del procedimiento si un comando no funciona (declarándolo).

### 2.4 Cuándo escalar al usuario

Bloqueo real de entorno, contradicción entre criterios que Claude no pueda resolver o acción irreversible no cubierta. **No** por decisiones técnicas ni por KO repetidos.

---

## 3. Lecciones de F1 incorporadas (auditoría de OpenCode y cierre)

| Hallazgo / lección | Consecuencia en F2 |
|---|---|
| **F1-V1-02 (medio):** datos YAML válidos pero mal tipados (`release.yaml` con `proposals: 5`, propuesta con `base: null`, `contracts: 5`) abortan la instantánea con `internal error:` (exit 4) y pierden el resto del producto; `status` empeora (traza, exit 1) | **Núcleo de F2 (§6).** Capa de validación de forma + prueba sistemática por mutación + casos nombrados. Los tres casos de OpenCode son pruebas de regresión con nombre. |
| **F1 detecta datos malformados inspeccionando la traza de pila** (`_missing_task_state`, `_missing_proposal_base`: `tb_frame`, `f_locals`, `f_code`) | **Se sustituye** por un discriminador explícito (§6.2). No debe quedar introspección de marcos de pila. |
| **F1-V1-01 (bajo):** la nota de sprint sale como «1 cancelada(s): …» y el plan normativo dice «1 cancelada: …» | Se corrige con regla de plural (§5.7) y prueba. |
| **F1-V1-03 (bajo):** faltaba `evidencia/orden/` pese a figurar en la estructura | La estructura de evidencia de F2 (§10) lista **todas** las carpetas que se crearán; cada criterio nombra su fichero; no se declara carpeta sin crearla. |
| **F1-V1-04 (bajo):** no se hasheó el contenido de los ficheros sin seguimiento de main en S0 | **S0 de F2 los hashea** (contenido, recursivo, incluido `dsdd/`) antes y después (§7). |
| **F1-V1-05 (bajo):** el criterio A4 decía «donde `status` falla, `snapshot` emite error de alcance» aun cuando F1 tenía prohibido leer operaciones | En F2 las operaciones **sí** se leen: el criterio aplica a **todas** las fuentes de F1+F2 y se redacta sin excepción (F2-A4). |
| **F0/S6 C4:** un registro de operación truncado aborta `status` (35/166) | Es el caso estrella de F2: un `operations/*.json` truncado produce un error de `operation/<id>` y **las demás operaciones se listan**. |
| **F0/S6 C5:** 125/179 lecturas mixtas con un `finding` real; ABA | `consistency` sigue `{"checked": false}`; **ninguna prueba ni documento de F2 afirma coherencia**; `docs/snapshot.md` amplía «Lecturas no fijadas» con las fuentes nuevas (§7 S7). Nota: bloqueos (de `findings`) y etapas (de refs de task) se leen en momentos distintos y pueden discrepar. |
| **F0/S5:** selección y cierre de `deliver` son `blocked` indistinguibles sin leer texto | Se emiten como `blocked` genérico con `short`; sin `confirmation` (U14). |
| **F0/generador:** hallazgos ambiguos, `plan.yaml` ilegible y registros de operación malformados no se generan | F2 los construye de forma **sintética y declarada** en `fixtures/` (§8.3). |
| **Cobertura declarada de F1:** refs extra, interrupciones sintéticas, hallazgos ambiguos sin demostrar | F2 cubre los que puede y deja `cobertura.md` con lo no demostrado. |
| **G1 de F1:** 175 pruebas `OK`, ≈ 466 s, sola | Línea base de F2: **175 `OK`**; G1 al final de cada iteración, **sola**. |
| **Worktree del validador:** OpenCode usa un checkout propio del SHA final | Se mantiene (§11.2). |
| **Pendientes del usuario** (S1 manual, S4 real, integrar la rama) | F2 no depende de ellos y **no los da por resueltos**. |

---

## 4. Contexto verificado (solo lectura, 5-dic-2026)

| Hecho | Evidencia |
|---|---|
| Rama `visual-snapshot` en `4bce551` (`fix: detectar planes vacíos en snapshot`), cinco commits sobre `8b2a58b`; árbol limpio | `git -C ~/orca/workspaces/DSDD/visual-snapshot log/status` |
| `src/dsdd/snapshot.py`: 192 líneas; `run(product)`; helpers `_error`, `_missing_task_state`, `_missing_proposal_base` (introspección de pila), `_validate_proposal_shape` (parcial: título, `tasks`, id/repo/title/priority/depends_on), `_harness` | lectura |
| Lo que F1 ya valida: `title`/`tasks` de la proposal, forma de cada task, `opened`, estado de task conocido, plan vacío frente a plan ausente | lectura |
| Lo que F1 **no** valida y rompe: `release.proposals` (se hace `.update(record.get('proposals', {}))`), `proposal.base` (`git.resolve(..., data["base"])` en `proposals.frozen`), `contracts` (`.items()`, `entry["path"]`, `entry["sha256"]`) | auditoría F1-V1-02 |
| `cli.py`: F1 añadió subparser, `_read_only`, `_dispatch` (`snapshot.run(product)`), una rama `snapshot` en `_run` que convierte excepciones inesperadas en `{"error": "internal error: …", "exit_code": 4}`, y salida JSON en `_print` | `git diff 8b2a58b..HEAD -- src/dsdd/cli.py` |
| El esquema: `reference/snapshot-schema.json` (499 líneas), 14 ejemplos (`valid/` 3, `partial/` 3, `invalid/` 8), validador de pruebas con subconjunto de JSON Schema y `x-uniqueBy`/`x-identityBy` | `docs/snapshot.md`, `tests/snapshot_schema_support.py` |
| Pruebas de snapshot: 17 (`tests/test_snapshot.py`, `test_snapshot_integration.py`, `test_snapshot_schema.py`) que fijan `blockers: null`, `blockers_incomplete: true`, `action: null`, `action_unknown: true`, `phases: null`, los cuatro componentes `not-implemented` y el ejemplo inválido `blockers-array.json` | lectura |
| Fuentes de F2 en el harness: `proposals.findings(product, proposal)` (devuelve dict por ID; lanza `Blocked` si dos registros distintos comparten ID), `tasks.record_path`, `Store.operations(product.root)` (lee todos los registros sin aislar), `Product.key` y `<state>/drafts/<key>/<ref>.json` (`proposals.py:438,474`) | lectura |
| Reglas de `status` que F2 refleja: bloqueos de una task = dependencias (`depends_on` cuyo `task_status` no es `implemented`/`integrated`, mensaje `"<X> must be implemented in <repo>"`) + hallazgos no resueltos con `blocks`, sin `phase`, que afectan al par `(task, repo)` (mensaje `"<id>: <summary>"`); no se calculan para `cancelled`/`integrated`; `action` solo si no hay bloqueos y el estado está en `{pending, planning, draft → plan; planned, implementing → implement; implemented → integrate}` | `queries.py:46-110`, `tasks.py:58-72` |
| Un `deliver` sin confirmar deja un registro `blocked` con el texto del bloqueo; los registros guardan `id, command, args, cwd, product, updated, state, steps, answers` y opcionalmente `blocker`, `pending`, `pending_role`, `configuration_specs_sha`, `result` | `storage.py:142-148`, `cli.py:242-268`, F0/S5 |
| `cli.py` parsea `record["args"]` con `parser.parse_args(...)` al reanudar; `argparse` llama a `sys.exit` ante argumentos inválidos | `cli.py` (`_run`, rama `resume`) |
| Generador F0 (`fixtures/build_fixture.py`, `build_f1_fixture.py`) con presets `small`, `e19`, `delivery`, `barrier`, `custom` (`--finding`, `--close-findings`, `--task-state`, `--draft-proposals`, `--operation role|question|blocked|interrupted`); no genera ambiguos ni planes o registros corruptos | `fixtures/README.md`, F0 `limites.md` |
| Scripts de F1 reutilizables en DSDD-Visual: `compare_status_snapshot.py`, `compare_existing_cli.py`, `check_snapshot_readonly.py`, `probe_snapshot_errors.py`, `probe_snapshot_global_errors.py`, `normalize_status.py`, `fingerprint.py` | `fixtures/` |
| Estado administrativo: F0 y F1 con `cierre.md`; `docs/fases/estado.md` marca F2 «En detalle» | `docs/fases/` |

Codex reconfirma estos hechos en la admisión (S0) y registra diferencias.

---

## 5. Contrato normativo de F2 (qué cambia respecto a F1)

La **versión del esquema sigue siendo `0`** (experimental): no existe aún ningún consumidor (el visor pinea un SHA en F4) y los cambios **amplían** tipos que F1 dejaba en `null`. Se documenta en `docs/snapshot.md` («Historial») que el SHA `4bce551` emitía un subconjunto más estricto. Si Codex cree que hace falta incrementar la versión, lo declara como desviación.

Las claves y formas que siguen son normativas; la estructura interna es libre (§2.3). Si hace falta desviarse del contrato, se declara y Claude reconcilia el plan al cierre.

### 5.1 Componentes

Los ocho componentes se calculan: `status` ∈ {`ok`, `error`} y **ninguno emite `not-implemented`** (el valor sigue permitido por el esquema solo por compatibilidad con la salida de F1). `errors[]` lleva los errores de ese componente con el objeto de §6.3 de F1 (`code, component, scope, message ≤ 2000, retryable`). Un error de una unidad **nunca** hace fallar la instantánea (éxito 0, parcial).

Códigos nuevos: `plan-unreadable`, `findings-unreadable`, `operation-unreadable`, `draft-unreadable`, `state-dir-unreadable`; los de F1 se conservan. `retryable` sigue la tabla de F1 (`Invalid`/forma → `false`; `OSError` y fallos de `git` o `Blocked` → `true`). Un hallazgo ambiguo es `Blocked` y por tanto `retryable: true` aunque en la práctica sea estable: se documenta como límite (el visor lo trata por repetición, F4).

### 5.2 Tasks

Campos nuevos o que dejan de ser `null`:

| Campo | Valor |
|---|---|
| `blockers` | Lista de `{kind, ref, message, short}` o `null` si los hallazgos de su proposal no se pudieron leer. `kind` ∈ {`dependency`, `finding`}: `dependency` → `ref` es la task de la que depende y `message` es exactamente el de `status` (`"<X> must be implemented in <repo>"`); `finding` → `ref` es el ID del hallazgo y `message` es `"<id>: <summary>"`. `short` = primera línea de `message` truncada a 140 caracteres. Para tasks `cancelled` o `integrated` es `[]` (conocido, como `status`). |
| `blockers_incomplete` | `false` cuando `blockers` es una lista; `true` si es `null`. |
| `action` | `{id, command, reason}` idéntico al de `status` cuando `status` lo emitiría; `null` si no hay acción. |
| `action_unknown` | `false` si `action` se evaluó (incluido `null` por tener bloqueos o por estado sin acción); `true` si no se pudo evaluar (bloqueos desconocidos o estado desconocido/`error`). |
| `plan_status` | `"ok"` (plan leído), `"none"` (no se espera plan: `pending`, `planning` sin registro, `cancelled`) o `"error"` (esperado pero ilegible). Campo nuevo y requerido. |
| `phases` | Con `plan_status == "ok"`: `{total, completed: [ids], pending: [ids], blocked_by: {<phase-id>: [<finding-id>…]}, current}`; si no, `null`. **No hay `ready`:** calcularlo exigiría reimplementar los impedimentos por artefactos de otros repos de `implement` (`tasks.py:768-791`), sin forma de verificarlo contra `status` (R7). `current` = el ID de la única fase pendiente si `state == "implementing"` y hay exactamente una pendiente; si no, `null`. |
| `phase_findings` | Lista de IDs de hallazgos bloqueantes no resueltos **con fase acreditada** para esta task, o `null` si los hallazgos de su proposal son desconocidos. |
| `operations` | Lista de IDs de operaciones asociadas con acreditación (§5.5), o `null` si el componente `operations` no se pudo leer por completo. |

`state`, `commit`, `priority`, `depends_on`, `sprint` no cambian respecto a F1. Los bloqueos y la acción **reflejan** `tasks.blockers`/`queries.status` y se protegen con la prueba de equivalencia (R7); `proposals.findings` se llama **una vez por proposal** (no por task) y se prueba (F2-A9).

**Invariantes de forma** (se codifican en el validador de pruebas como reglas extra y se prueban con ejemplos): `blockers == null ⇔ blockers_incomplete == true`; `action_unknown == true ⇒ action == null`; `phases != null ⇔ plan_status == "ok"`; `status == "error" ⇒ state == null ∧ commit == null`.

### 5.3 Hallazgos (`findings` de nivel superior)

Lista (posiblemente vacía) de hallazgos **no resueltos** de proposals cuya lectura de hallazgos fue correcta; `null` solo si `proposals` es `null`. «No resuelto» aplica la regla de `status` (decisión de la proposal distinta de `deferred`/`postponed`); los resueltos **no** aparecen ni marcan tarjetas. Cada entrada: `{id, proposal, summary, blocking, phase, repo, task, affected: [{task, repo, accredited, phase_accredited}]}` con `blocking` = campo `blocks` de DSDD. `accredited` = el par `(task, repo)` existe en las tasks de esa proposal; `phase_accredited` = el hallazgo tiene `phase`, el plan de ese par es legible (`plan_status == "ok"`) y el ID de fase existe en sus `phases`. Cada proposal lleva `findings_status` ∈ {`ok`, `error`} (campo nuevo y requerido) y, si es `error`, su `error` con scope `findings/<proposal>`; **sus tasks** pasan a `blockers: null`, `blockers_incomplete: true`, `action: null`, `action_unknown: true`, `phase_findings: null`; las demás proposals no cambian.

### 5.4 Operaciones

Lista de las operaciones no completadas del producto leídas de `<state>/operations/*.json`, **una a una dentro de una frontera**: `{id, subcommand, line, state, kind, updated_at, age_s, task, reason, short, pending}`.

- Se incluyen las de `record["product"] == str(product.root)` y `state != "complete"`, como `Store.operations`. Un registro ilegible o con forma inválida **no se puede atribuir a un producto**: se informa como error `operation-unreadable` con scope `operation/<nombre de fichero>` y mensaje que indica que puede pertenecer a otro producto; **las demás operaciones se listan**.
- `kind`: `question` (hay `pending`), `role` (`state == "waiting-role"`), `blocked` (`state == "blocked"` sin `pending`; **incluye** un `deliver` bloqueado: no hay `confirmation`, U14), `interrupted`, `running`.
- `subcommand` = `record["command"]`; `line` = el subcomando con sus argumentos posicionales reconstruida con el **analizador de la CLI** (como hace `resume`); si `parse_args` falla (`SystemExit`), la operación se lista igualmente con `line: null` y `task: null` (no es un error del registro) y sin ruido en `stderr`.
- `task` = `{key, accredited: true}` **solo** si el subcomando es `plan`, `implement`, `finding` o `integrate` y la terna `(proposal, task, repo)` existe en las tasks del snapshot; si no, `null`. Las operaciones asociadas se enlazan en `tasks[].operations` y **siguen** en la lista global.
- `updated_at` = `updated` del registro; `age_s` = segundos entre `updated` y un único `now` por instantánea (`generated_at`); `short` = primera línea de `blocker` o de `pending.question`, ≤ 140; `reason` = `blocker`/pregunta completos o `null`. **No hay umbral, `stale` ni agrupación por antigüedad** (U16): solo la edad.
- Orden: `updated` descendente y luego `id`. El directorio de operaciones **ausente** es una lista vacía (ausencia válida); ilegible por permisos → `components.operations.status = "error"`, scope `state-dir`, `operations` = lista de lo que se pudo leer, o `null` si no se pudo listar.

### 5.5 Aperturas (`opening`)

Lista de borradores `<state>/drafts/<product.key>/<ref>.json` cuya `ref` **no** aparece entre las proposals congeladas (`propose/<ref>/propose.yaml`) ni entre las entregadas: `{ref, status, title, updated_at}` con `updated_at` = `mtime` del fichero (UTC; el registro no guarda fecha, B-08 de la auditoría v2) y `title` = `agreement.title` validado. Un borrador ilegible o mal formado → entrada `{ref, status: "error", error}` y error `draft-unreadable` con scope `draft/<ref>`. Directorio ausente → lista vacía. Directorio ilegible → `opening: null` y error `state-dir-unreadable`. Sin escrituras ni creación de directorios.

### 5.6 Sprints (ajuste de F1-V1-01)

`note` usa plural: `"1 cancelada: DSDD no la cuenta como integrada"` y `"N canceladas: DSDD no las cuenta como integradas"` (N > 1); `null` si no hay canceladas. El resto de reglas de F1 se mantienen.

---

## 6. Capa de validación de forma (F1-V1-02) — el núcleo de F2

### 6.1 Principio

**Una forma mal tipada en un fichero que `snapshot` lee (directa o indirectamente a través de funciones del harness) es un error de datos localizado, nunca un fallo de la instantánea.** Una excepción de programación sigue siendo exit 4.

### 6.2 Discriminador explícito (sustituye a la inspección de pila)

Alrededor de **cada llamada que interpreta datos** (`proposals.frozen`, `proposals.findings`, `tasks.task_status`, `read_mapping`, lectura de operaciones y borradores) se aplica este procedimiento:

1. Ejecutar la llamada.
2. Si lanza `DSDDError`, `OSError` o `UnicodeError` → error localizado como en F1.
3. Si lanza `KeyError`, `TypeError`, `AttributeError`, `ValueError` o `IndexError` → **validar la forma de la entrada cruda** (releyéndola con la misma función de lectura) con el validador de formas de §6.3. Si el validador encuentra una violación → error localizado `Invalid` con la ruta del campo y el motivo (`retryable: false`). **Si el validador no encuentra ninguna** → es un posible error de programación o un hueco del validador: **se propaga** (exit 4).
4. Cualquier otra excepción se propaga.

Esto elimina `tb_frame`/`f_locals`/`f_code`: **no debe quedar ninguna introspección de marcos de pila** (comprobable por búsqueda en el código).

### 6.3 Validador de formas

Un validador por estructura, con ruta de campo en el mensaje (`propose.yaml: contracts.<id>.path: se esperaba texto, hay int`). Cubre **todos los campos que `snapshot` o las funciones reutilizadas leen**; mínimo:

| Estructura | Campos y tipos exigidos (mínimo) |
|---|---|
| `release/*/release.yaml` | mapping; `state` texto; `proposals` mapping (o lista de textos si DSDD la admite) cuyas claves/valores se usan como IDs |
| `propose/<ref>/propose.yaml` | mapping; `state` texto; `base` texto no vacío; `title`, `opened` texto; `tasks` lista de mappings con `id`, `repo`, `title` texto, `priority` entero, `depends_on` lista de textos, `cases` lista de textos, `state` ∈ {`active`, `cancelled`} si existe; `sprints` lista de `{id, tasks: [{task, repo}]}` si existe; `contracts` mapping de mappings con `path`, `sha256`, `revision` texto; `decisions` lista de mappings con `finding`, `decision` texto; `review` mapping si existe; `points` lista de mappings |
| `docs/plans/<p>/<t>/plan.yaml` | mapping; `state` texto; `phases` lista de mappings con `id` texto; `completed_phases` lista de textos |
| `docs/plans/<p>/<t>/findings.yaml` | mapping; `findings` lista de mappings con `id`, `summary` texto, `blocks` booleano, `affected` lista de pares `[task, repo]` de textos, `phase` texto o `null`, `repo`, `task` texto |
| `<state>/operations/<id>.json` | mapping; `id` texto; `command` texto; `args` lista de textos; `product` texto o `null`; `updated` texto ISO; `state` texto; `blocker` texto o `null`; `pending` mapping o `null` |
| `<state>/drafts/<key>/<ref>.json` | mapping; `agreement` mapping con `title` texto |

La tabla es **mínima**: Codex la completa con los campos que descubra que el código reutilizado lee; la prueba de mutación (§8.2.2) es la que demuestra la cobertura.

### 6.4 Lo que no se reimplementa

Los impedimentos de fase por **artefactos de otros repos** (`tasks.py:775-780` para hallazgos y la comprobación de `artifacts`) y la elegibilidad de `implement` no se calculan; por eso no hay `phases.ready`. `phases.blocked_by` solo refleja hallazgos bloqueantes no resueltos con esa fase (dato directo de `findings`).

---

## 7. Procedimiento y orden de implementación

**Contrato y formas primero**, luego fuentes, luego pruebas, luego comparación. G1 no se paraleliza con nada.

**S0 · Admisión y huellas «antes»**
1. Reconfirmar §4; registrar diferencias en `evidencia/entorno/antes.txt`.
2. Verificar que la worktree `~/orca/workspaces/DSDD/visual-snapshot` está en `4bce551`, limpia, y que `dsdd` se importa desde ella (comprobación de import; si no, entorno virtual propio en `/private/tmp/dsdd-visual-f2`). No crear ramas ni worktrees nuevas.
3. Huellas, con el mismo método antes y después: árbol principal de DSDD (`HEAD`, `status` hasheado, ramas, worktrees), **contenido recursivo hasheado de sus ficheros sin seguimiento (`docs/data-model-consolidation-plan.md`, `dsdd/`)**, `DSDD-2` (estado y sus tres ficheros), estado real y caché (lista y hash), manifiestos de F0 y F1 (`shasum -c`), recuento de `/tmp/dsdd-suite-resources-<uid>`, versiones.
4. Extraer y guardar el **conjunto de IDs de prueba** de la línea base F1 (175) para comparar al final.

**S1 · Contrato**: actualizar `reference/snapshot-schema.json` (tipos de §5, `plan_status`, `findings_status`, invariantes) y **reemplazar** los ejemplos afectados: `invalid/blockers-array.json` deja de ser inválido (se sustituye por inválidos nuevos), añadir ejemplos válidos con bloqueos, acción, fases, hallazgos, operaciones y aperturas; parciales (hallazgos ilegibles de una proposal, plan ilegible de una task, un registro de operación ilegible, un borrador ilegible, directorio de estado ilegible); y **≥ 12 inválidos** (incumplimiento de cada invariante de §5.2, `blockers` con `kind` desconocido, `phases` con `ready`… etc.). Extender el validador de pruebas con las reglas extra (invariantes) y probarlas.

**S2 · Capa de validación de forma** (§6.3) y discriminador (§6.2); **retirar** la inspección de pila de F1 manteniendo (y probando) sus comportamientos; añadir las pruebas de regresión con nombre de F1-V1-02 (`release proposals: 5`, `base: null`, `contracts: 5`) **antes** de seguir.

**S3 · Fuentes por proposal**: hallazgos (una llamada por proposal) → bloqueos y acción por task → fases desde `plan.yaml` (solo según `state`, no por `commit == null`) → `phase_findings`.

**S4 · Operaciones y aperturas**: lectura aislada por registro (§5.4), asociación con el analizador de la CLI, edad con un único `now`, aperturas (§5.5). Sin escrituras ni locks.

**S5 · Integración**: `cli.py` solo para pasar el estado a `snapshot.run` (cambio de la llamada); salida y códigos como en F1. Los comandos existentes no cambian.

**S6 · Pruebas G2** (§8) junto al código; **sprints** (plural, F1-V1-01).

**S7 · Documentación**: `docs/snapshot.md` (contrato completo de F2, tabla de formas, «Historial» con el cambio respecto a `4bce551`, lecturas no fijadas ampliadas con findings/planes/operaciones/borradores, límites: sin coherencia, `ready` no calculado, ambigüedad `retryable`). **No** tocar `docs/workflow.md`.

**S8 · Comparación con `status`** sobre fixtures (§8.3), caracterización de los fallos de `status`, cobertura no demostrada.

**S9 · Cierre**: G1 completa **sola**; commits en `visual-snapshot` (varios; sin atribución a IA); árbol limpio; huellas «después» y comparación; manifiesto de los entregables de DSDD-Visual; `hallazgos-para-F3.md`; `informe-implementacion.md`.

---

## 8. Pruebas

### 8.1 Grupos y comandos (desde la worktree, entorno aislado como en F1: `DSDD_STATE_DIR`, `DSDD_HOOK_STATE`, `TMPDIR` temporales, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<worktree>/src`)

| Grupo | Qué | Esperado |
|---|---|---|
| **G1** | Suite completa: `$PY -m unittest discover -s tests -v` | **175 previas `OK`** (158 del harness + 17 de F1, con las modificaciones enumeradas de F1) + las nuevas; 0 fallos/errores/saltos nuevos; **ningún ID perdido** |
| **G2** | Pruebas nuevas y ajustadas de `snapshot` (`tests/test_snapshot*.py` y soportes) | todas `OK` |
| **Comparación** | `status` frente a `snapshot` en fixtures (script de `fixtures/`) | 0 diferencias en los campos comparados; fallos de `status` caracterizados |

### 8.2 Contenido mínimo de G2

1. **Contrato real:** valida contra el esquema y las invariantes sobre un producto con bloqueos, acción, fases, hallazgos, operaciones y aperturas; ningún `[]` ni `null` en lo que se calcula con éxito; `components` sin `not-implemented`; `consistency == {"checked": false}`.
2. **Mutación sistemática de formas (prueba clave de F1-V1-02).** Para cada estructura de §6.3, partir de un ejemplo **válido** y, **para cada ruta de campo** del documento (cada clave y cada elemento de lista, a todos los niveles), sustituir su valor por cada uno de `null`, `0`, `""`, `[]`, `{}`, `true` y `"x"` (omitiendo los casos que dejen el dato válido). Para **cada mutación**: `snapshot` **no** termina con exit 4 ni traza; el resultado es éxito válido contra el esquema con el dato ausente o degradado, o **error localizado** (scope correcto, `retryable: false`, mensaje con la ruta del campo); **las demás unidades salen intactas**. La prueba registra el nº de mutaciones por estructura y falla si alguna produce exit 4. El mecanismo de inyección (fixtures reales, parcheo de la lectura cruda para pasar a las funciones reales del harness, etc.) es libre, pero las funciones de interpretación del harness deben ejecutarse **de verdad**.
3. **Regresión nombrada de F1-V1-02:** `release.yaml` con `proposals: 5` → error `release-unreadable`, `proposals`/`tasks` `null`; propuesta con `base: null` → error `proposal-unreadable` solo de esa proposal; propuesta con `contracts: 5` → ídem; en los tres casos exit 0 y las demás proposals intactas.
4. **Error de programación sigue siendo exit 4:** inyectar una excepción en código que no interpreta datos (p. ej. parchear una función propia del snapshot) → exit 4 con `internal error:`; y un `KeyError`/`TypeError` lanzado por una función del harness con **entrada válida** (el validador no halla violación) → se propaga (exit 4), no se convierte en dato.
5. **Ausencia de introspección de pila:** una prueba (o comprobación en la evidencia) que busque `tb_frame`, `f_locals`, `f_code`, `__traceback__` en `src/dsdd/snapshot*.py` y falle si aparecen.
6. **Bloqueos y acción:** dependencia no cumplida (`kind: dependency`, mensaje exacto de `status`); hallazgo bloqueante de task (`kind: finding`, `ref` = ID); hallazgo con `phase` **no** bloquea la task; task `cancelled`/`integrated` → `[]`; acción solo sin bloqueos y con estado accionable; `action_unknown` y `blockers_incomplete` cuando los hallazgos de la proposal fallan (ID ambiguo sintético) y **las demás proposals no cambian**; `findings` se llama **una vez por proposal** (contador).
7. **Hallazgos:** cerrados por decisión excluidos; `deferred`/`postponed` siguen activos; acreditación `accredited`/`phase_accredited` verdadera y falsa (par inexistente; fase inexistente; plan ilegible); hallazgos sobre tasks integradas o canceladas aparecen en la lista global y no marcan tarjetas.
8. **Fases:** `plan_status` en `ok`/`none`/`error`; `implementing` con una y con varias fases pendientes (`current` solo con exactamente una); `blocked_by` por hallazgo con fase; plan ilegible aísla **solo** esa task; lectura por `state`, no por `commit == null` (`planning` con commit sin plan → `none`).
9. **Operaciones:** una operación de cada `kind`; asociación acreditada (`plan`, `implement`, `finding`, `integrate` con terna existente) y **no** asociación en otros casos (`deliver`, terna inexistente, `args` inválidos que hacen fallar `parse_args` sin salida a `stderr`); **registro truncado** → error `operation/<archivo>` y **las demás se listan**; registro con forma inválida (por mutación); directorio ausente → lista vacía; `deliver` bloqueado → `blocked` genérico con `short`; edad calculada con un único `now`; orden estable; **ningún campo `stale`**.
10. **Aperturas:** borrador abierto aparece con título y `mtime`; borrador de proposal ya congelada o entregada no aparece; borrador malformado → error `draft/<ref>`; directorio ausente → `[]`; sin creación de directorios.
11. **No escritura:** `snapshot` ×≥ 20 sobre un producto con operaciones y borradores no cambia nada (**incluidos `locks/`, el nº de ficheros de `operations/` y `drafts/`**) ni crea `__pycache__`.
12. **Sprints:** nota con plural («1 cancelada» / «2 canceladas»).
13. **Pruebas de F1 que cambian:** las que fijaban `null`/`not-implemented` se actualizan con su motivo; el informe las **enumera**; todas las demás permanecen idénticas.
14. **No regresión de la CLI:** `status` y `validate` dan la misma salida que en `4bce551`/`8b2a58b` sobre el producto de prueba.

### 8.3 Comparación con `status` y fixtures (fuera de la suite de DSDD)

Reutilizar y ampliar `compare_status_snapshot.py`. Fixtures (construidos con el generador de F0 sobre el código **original** `8b2a58b`, en `/private/tmp/dsdd-visual-f2/`): `small`, `barrier`, `delivery`, `custom` con `--finding alpha:T03:finish`, `--close-findings`, `--task-state …:implementing`, `--draft-proposals`, `--operation question|role|blocked`, y `e19`. Comparar **por clave**:
- tasks: `state`, `commit`, y **bloqueos** (conjunto de `message` idéntico al de `status` para las tasks que no son `cancelled`/`integrated`), `action` (`command`, `reason`);
- `findings`: mismo conjunto de IDs y `summary`/`affected`/`phase`/`blocks` que `status.findings` (que ya excluye resueltos);
- `operations`: mismos `id`, `state`, `blocker`, `pending`, subcomando que `status.operations`.

**Fixtures sintéticos declarados** (construidos en `fixtures/` y marcados como sintéticos; no los genera el harness): **hallazgo ambiguo** (dos registros distintos con el mismo ID en refs distintas), **`plan.yaml` ilegible** y **con tipos mal formados** en el commit de una task, **registros de operación** truncados y mal tipados, **borrador** mal formado, **hallazgo de fase no acreditado** (fase inexistente), **hallazgo sobre task integrada y sobre cancelada**. En ellos `status` falla (se **caracteriza**) y `snapshot` debe producir error localizado, no datos vacíos ni caída.

**Cobertura no demostrada** (hallazgos con combinaciones no generadas, interrupciones reales, refs extra reales): se lista en `cobertura.md`, no se afirma.

---

## 9. Criterios de aceptación (objetivos y verificables)

| ID | Criterio | Verificación | Evidencia |
|---|---|---|---|
| **F2-A1** | **G1 completa:** las **175** pruebas previas `OK` (158 del harness sin modificar) más las nuevas; 0 fallos/errores/saltos nuevos; **0 IDs perdidos**; `dsdd` importado desde la worktree; ejecutada **sola**; las pruebas de F1 modificadas están enumeradas con motivo y ninguna del harness fue tocada. | El validador ejecuta G1 una vez en un **checkout limpio del SHA final** y compara conjuntos de IDs contra los 175 de F1; revisa el diff de `tests/` | `g1/run*.txt`, `.exit`, `import-check.txt`, `ids-f1.txt`, `ids-f2.txt`, `tests-modificados.md` |
| **F2-A2** | **No escritura:** `snapshot` ×≥ 20 sobre un producto con operaciones y borradores no cambia docs, repos, estado (**`locks/`, `operations/`, `drafts/` incluidos**) ni el checkout salvo artefactos ignorados documentados; sin `__pycache__`; no se crea ningún directorio de estado. | Prueba G2 + el validador la repite en un fixture propio | `no-escritura/*.json` |
| **F2-A3** | **Esquema e invariantes:** la salida real valida; ≥ 12 inválidos nuevos son rechazados con el motivo esperado (cada invariante de §5.2); válidos y parciales pasan; el validador añade un inválido propio. | Pruebas de esquema + inválido del validador | `schema/resultados.json` |
| **F2-A4** | **Equivalencia y fallos de `status`, para todas las fuentes de F1 y F2 (sin excepción):** en todos los fixtures de §8.3 `snapshot` coincide por clave con `status` (estado, commit, bloqueos, acción, hallazgos, operaciones); **donde `status` falla por datos, `snapshot` devuelve éxito con error localizado de alcance y no datos vacíos ni exit 4**, incluidos un `operations/*.json` truncado y un hallazgo ambiguo. | Script de comparación; el validador reconstruye al menos `small`, `barrier`, `custom` (con hallazgo, operaciones y borradores), `e19` y los sintéticos | `equivalencia/*.json`, `caracterizacion-fallos.json`, `cobertura.md` |
| **F2-A5** | **Formas mal tipadas (F1-V1-02):** (a) los tres casos de regresión de §8.2.3 pasan; (b) la **mutación sistemática** de §8.2.2 sobre **todas** las estructuras de §6.3 no produce **ningún** exit 4 ni traza (se informa el nº de mutaciones por estructura); (c) un error de programación y un fallo del harness con entrada válida **siguen** siendo exit 4. | Pruebas G2; el validador ejecuta la mutación sobre `propose.yaml`, `plan.yaml`, `findings.yaml` y registros de operación **con sus propios valores** y añade ≥ 3 mutaciones de otros campos | `formas/mutacion.json`, `formas/regresion-f1-v1-02.json`, `formas/exit4.json` |
| **F2-A6** | **Sin introspección de pila:** `src/dsdd/snapshot*.py` no contiene `tb_frame`, `f_locals`, `f_code` ni lógica equivalente que decida por el marco de pila; el discriminador de §6.2 está implementado y probado. | Búsqueda en el código + prueba | `formas/busqueda-pila.txt` |
| **F2-A7** | **Bloqueos y acción:** `kind`/`ref`/`message` conforme a §5.2; hallazgo con fase no bloquea; `cancelled`/`integrated` → `[]`; `action` solo sin bloqueos y con estado accionable; `blockers_incomplete`/`action_unknown`/`phase_findings` desconocidos **solo** en las tasks de la proposal cuyos hallazgos fallan; las demás intactas; **nunca `[]` por error**. | G2 + escaneo del JSON de cada fixture | `bloqueos/*.json`, `contrato/escaneo.json` |
| **F2-A8** | **Hallazgos y fases:** resueltos excluidos; `accredited`/`phase_accredited` correctos (incluidos par inexistente, fase inexistente y plan ilegible); hallazgos de tasks integradas/canceladas en la lista global y sin marcar tarjetas; `plan_status` ok/none/error; `phases` conforme a §5.2 **sin `ready`**; `current` solo con una pendiente en `implementing`; plan ilegible aísla solo esa task; lectura por `state`. | G2 + fixtures | `hallazgos/*.json`, `fases/*.json` |
| **F2-A9** | **Operaciones y aperturas:** conforme a §5.4–§5.5; registro truncado o mal tipado → error `operation/<archivo>` y las demás se listan; asociación acreditada solo en los casos de §5.4; `deliver` bloqueado = `blocked` genérico; **ningún `stale`/umbral/agrupación por antigüedad**; edad con un único `now`; aperturas excluyen congeladas y entregadas; borrador malformado aislado; `findings` llamado **una vez por proposal**. | G2 + fixtures + contador | `operaciones/*.json`, `aperturas/*.json` |
| **F2-A10** | **Preservación y aislamiento:** árbol principal de DSDD, **contenido** de sus ficheros sin seguimiento, `DSDD-2`, ramas y worktrees existentes, estado real y caché real **idénticos** antes/después; manifiestos F0 y F1 siguen verificando; ninguna rama ni worktree nueva; ningún producto real tocado. | Huellas de S0 frente a S9 | `entorno/antes.txt`, `despues.txt`, `comparacion.txt` |
| **F2-A11** | **Cero cambio en comandos existentes:** `git diff --stat 4bce551..SHA` y `8b2a58b..SHA` tocan **solo** la lista permitida de §12; `cli.py` solo cambia la llamada a `snapshot.run` y gana líneas; `docs/workflow.md` **sin cambios** respecto a F1; `status` y `validate` dan salidas idénticas a las de la base en los fixtures. | Revisión del diff; comparación de salidas | `git/diff-stat-f2.txt`, `git/diff-stat-acumulado.txt`, `git/cli-diff.txt`, `no-regresion/*.json` |
| **F2-A12** | **Documentación y límites:** `docs/snapshot.md` completo (contrato F2, tabla de formas, historial respecto a `4bce551`, lecturas no fijadas ampliadas, límites: sin coherencia, sin `ready`, `retryable` de ambigüedad); ninguna prueba ni texto afirma coherencia; sprint con plural. | Revisión de documentación y pruebas | `docs/snapshot.md`, `contrato/revision-coherencia.md` |
| **F2-A13** | **Ancla, commits y entregables:** el SHA final es el HEAD de `visual-snapshot` con árbol limpio y `4bce551` como ancestro; commits sin atribución a IA; manifiesto de DSDD-Visual verificado antes y después; `hallazgos-para-F3.md` e `informe-implementacion.md` presentes; **toda carpeta de evidencia citada existe**. | `git log`, `git status`, `shasum -a 256 -c`, comprobación de rutas | `git/log.txt`, `manifiesto-sha256.txt` |

**Entorno del usuario (no bloquea el OK técnico de F2):** ninguno propio. Siguen `PENDIENTE-USUARIO` y **no se dan por resueltos**: protocolo manual de S1 (antes de F5), caso real de S4 y la integración de la rama en `main`.

---

## 10. Estructura de evidencia

```
DSDD-Visual/docs/fases/F2/
├── plan.md                          # este documento
├── informe-implementacion.md        # Codex (cada iteración; las anteriores se conservan con sufijo)
├── informe-validacion.md            # OpenCode (F0/F1 usaron auditoria-opencode.md; se acepta ese nombre si se declara)
├── hallazgos-para-F3.md             # Codex
└── evidencia/
    ├── manifiesto-sha256.txt        # solo entregables del repo DSDD-Visual
    ├── entorno/{antes,despues,comparacion}.txt
    ├── git/{log.txt,diff-stat-f2.txt,diff-stat-acumulado.txt,cli-diff.txt,allowlist.txt}
    ├── g1/{run*.txt,run*.exit,import-check.txt,ids-f1.txt,ids-f2.txt,tests-modificados.md,resumen.json}
    ├── g2/{run.txt,run.exit}
    ├── schema/resultados.json
    ├── formas/{mutacion.json,regresion-f1-v1-02.json,exit4.json,busqueda-pila.txt}
    ├── bloqueos/ hallazgos/ fases/ operaciones/ aperturas/
    ├── equivalencia/{<fixture>.json,caracterizacion-fallos.json,cobertura.md}
    ├── no-escritura/ no-regresion/ contrato/
    └── cierre.md                    # lo escribe el coordinador
DSDD-Visual/fixtures/                # comparación ampliada y constructores de fixtures sintéticos
DSDD (rama visual-snapshot)
    src/dsdd/snapshot*.py · src/dsdd/cli.py (solo la llamada) · reference/snapshot-schema.json
    reference/snapshot-examples/** · docs/snapshot.md · tests/test_snapshot*.py (+ soportes)
```

Fuera de los repos: `/private/tmp/dsdd-visual-f2/` y la worktree `~/orca/workspaces/DSDD/visual-snapshot`.

---

## 11. Qué recibe cada agente

### 11.1 Codex (implementación)

**Recibe:** este `plan.md`; el [plan v4](../../plan-dsdd-visual.md) (§5.2, §5.7, §6.2–§6.4, §12); `docs/fases/F1/` (informe, [auditoría](../F1/auditoria-opencode.md), `hallazgos-para-F2.md`, `cierre.md`); `docs/fases/F0/` (S6, generador); `$VISUAL/fixtures/`; la rama y worktree de F1 con su SHA `4bce551`.
**Debe:** ejecutar S0–S9 en orden (contrato y formas primero); trabajar **solo** en la worktree `visual-snapshot` y en `$VISUAL/fixtures/` + `docs/fases/F2/`; respetar R1–R8; **declarar toda desviación** (cambio de clave del contrato, campo del validador, prueba de F1 modificada); devolver `bloqueado` con preguntas solo ante ambigüedad del plan que impida seguir.
**Entrega `informe-implementacion.md`** con: resumen; SHA base (`4bce551`) y final; ficheros cambiados con motivo; por paso S0–S9 los comandos y resultados con enlace a evidencia; tabla F2-A1…A13 con «cumple / no cumple / no verificado / pendiente-usuario» y evidencia; **lista de pruebas de F1 modificadas con motivo**; nº de mutaciones por estructura; desviaciones; cobertura no demostrada; efectos fuera de los repos; qué debe mirar con más cuidado el validador (en particular: huecos del validador de formas y la equivalencia de bloqueos/acción).

### 11.2 OpenCode (validación)

**Recibe:** este `plan.md`; el SHA final de `visual-snapshot`; la ruta del manifiesto de DSDD-Visual; **no** el razonamiento de Codex. **Lee primero** el plan y el **diff completo** (`4bce551..SHA`), y **solo después** el informe del implementador.
**Debe, en este orden:**
1. Juzgar si el plan es verificable (si no, KO «plan defectuoso» → Claude).
2. Verificar manifiestos (F0, F1 y F2) y el SHA/árbol **antes y al terminar**; medir sus propias huellas (incluido el **contenido** de los ficheros sin seguimiento de main) antes y después.
3. Trabajar en un **checkout limpio y propio del SHA final** (no en la worktree de Codex), con entorno aislado.
4. Verificar la **lista permitida** de §12 en el diff incremental y acumulado, que `cli.py` solo cambia la llamada y gana líneas, que `docs/workflow.md` no cambió y que **ninguna prueba del harness se modificó**; revisar línea a línea las pruebas de F1 modificadas.
5. **Reejecutar por su cuenta:** G1 una vez, **sola**, y comparar IDs con los 175 de F1; G2; no escritura ×20; esquema con un inválido propio; equivalencia reconstruyendo `small`, `barrier`, `custom` (hallazgo, operaciones, borradores) y `e19` una vez; los fixtures sintéticos; **mutación sistemática con valores propios** sobre `propose.yaml`, `plan.yaml`, `findings.yaml` y registros de operación (≥ 3 mutaciones adicionales a las de Codex); los tres casos de F1-V1-02; un error de programación y un fallo con entrada válida (exit 4); búsqueda de introspección de pila.
6. **Buscar activamente lo que F2 pueda estar inventando:** `[]` donde debería haber `null`, bloqueos o acción afirmados cuando la lectura falló, operaciones de otro producto atribuidas, borradores ya congelados mostrados, `stale` u obsolescencia, `ready` calculado, hallazgos resueltos como activos, asociación a task sin acreditar, y afirmaciones de coherencia.
7. Emitir por cada F2-A* «cumple / no cumple / no verificado / pendiente-usuario» con evidencia; hallazgos `F2-Vk-nn` con severidad y evidencia; veredicto **OK** solo si se cumple la puerta de §12.
**No debe:** modificar código, plan ni evidencia de Codex; escribir fuera de su informe y su scratch; dar OK sin reejecutar.

---

## 12. Ancla de validación, lista permitida y puerta de OK

**Lista permitida** de ficheros en `git diff --stat 4bce551..SHA` (y en el acumulado `8b2a58b..SHA`): `src/dsdd/snapshot*.py`, `src/dsdd/cli.py` (solo la llamada a `snapshot.run` y líneas añadidas), `reference/snapshot-schema.json`, `reference/snapshot-examples/**`, `docs/snapshot.md`, `tests/test_snapshot*.py` y soportes de pruebas con prefijo `snapshot`. **Cualquier otro fichero modificado es hallazgo alto**, en particular `docs/workflow.md` y todo módulo del harness.

**Puerta de OK (plan §12.3 adaptado):** (a) el SHA validado es el **HEAD actual** de `visual-snapshot` con árbol limpio y `4bce551` ancestro; (b) manifiestos de DSDD-Visual (F2) coinciden antes y después y los de F0/F1 siguen verificando; (c) los resultados de G1/G2 que cuentan son los **reejecutados por el validador** sobre el SHA final; (d) los criterios `PENDIENTE-USUARIO` no cuentan como cumplidos; (e) sin hallazgos críticos o altos abiertos (los medios y bajos pasan al plan de F3 con ID). El coordinador escribe `cierre.md`. **Un cambio de código posterior anula la validación** de ese SHA.

---

## 13. Manejo de fallos específico de F2

| Situación | Tratamiento |
|---|---|
| Regresión en G1 | Se corrige; no se modifica ni salta la prueba. Una intermitente preexistente se caracteriza con ≥ 3 repeticiones. |
| `status` y `snapshot` difieren | Se investiga cuál es correcto con el código de DSDD; no se ajusta el comparador para ocultarlo. Si la diferencia es de orden, se compara por clave. |
| La mutación sistemática halla un exit 4 | Es un hueco del validador de formas o de la frontera: se **amplía el validador** (no se amplía `except` a `Exception`) y se añade la mutación como regresión. |
| Una forma mal tipada se convierte en dato aunque la entrada era válida | Hallazgo alto: el validador es demasiado estricto o inventa un error. |
| El contrato necesita un campo no previsto | Declarar la desviación; Claude reconcilia el plan v4 al cierre. Los campos opcionales no cambian `schema.version`. |
| Una regla de `status` no se puede reflejar sin reimplementar lógica no verificable | No se reimplementa (R7, §6.4); se emite desconocido y se documenta. |
| El generador no produce un caso | Fixture sintético declarado en `fixtures/` y en `cobertura.md`; si no es posible, queda como no demostrado. |
| El validador obtiene un resultado distinto | Declarar el margen; una diferencia cualitativa es hallazgo alto. |
| KO | Hallazgos `F2-Vk-nn` → Codex; el validador reverifica los fallidos **y** repite G1 completa. **Sin tope fijo de iteraciones**; ante repetición sin progreso o fallo de diseño del contrato, vuelve a Claude. |
| Desacuerdo Codex–OpenCode | Claude arbitra por los criterios de §9; si no los decide, el usuario. |
| Agente cae o agota tiempo | Se relanza el paso con las mismas entradas; el trabajo permanece en la rama. |

---

## 14. Entorno del usuario, límites y qué no se afirma

| Elemento | Estado |
|---|---|
| Protocolo manual de S1 (panel ≥ 50 %, trackpad) | `PENDIENTE-USUARIO`; necesario antes de F5; **no resuelto** |
| Producto DSDD real válido (caso real de S4) | `PENDIENTE-USUARIO`; **no resuelto** |
| Integración de `visual-snapshot` en `main` de DSDD (y conflicto potencial de `docs/workflow.md` con `DSDD-2`) | Decisión del usuario; fuera de F2 |
| Red | No necesaria |

**Límites:** salida **sin coherencia** (`consistency.checked = false`; bloqueos y etapas se leen en momentos distintos); sin `phases.ready`; sin rendimiento medido (F3 y F6); la equivalencia con `status` se demuestra solo sobre los fixtures generados y los sintéticos declarados; un hallazgo ambiguo es `retryable: true` por herencia de `Blocked` aunque sea estable.

---

## 15. Salida hacia F3

Al cerrar F2, el coordinador entrega a Claude para detallar F3: `cierre.md` de F2, el SHA, `hallazgos-para-F3.md`, `docs/snapshot.md`, el esquema, el comparador y la lista de **lecturas no fijadas** ampliada. F3 **no** se detalla ni inicia sin el `cierre.md` de F2.

---

## 16. Riesgos de F2

| Riesgo | Mitigación |
|---|---|
| Un validador de formas incompleto deja escapar exit 4 | Mutación sistemática por ruta y valor (F2-A5) + validador con mutaciones propias |
| Un validador demasiado estricto inventa errores donde DSDD acepta el dato | Prueba con entrada válida + comparación con `status` en fixtures reales |
| Reflejar `tasks.blockers` diverge de `status` con el tiempo | Equivalencia sobre todos los fixtures (R7, F2-A4) y declaración en el código |
| Llamadas por task a `findings` reintroducen el coste cuadrático | Una llamada por proposal con contador en G2 (F2-A9); el rendimiento fino es F3 |
| Atribuir operaciones de otro producto | Filtrado por `product`; registros no atribuibles se informan como error, no como operación |
| Modificar pruebas de F1 de más | R6: enumeración con motivo, revisión del validador del diff de `tests/` |
| Conflicto de integración de `docs/workflow.md` | F2 no vuelve a tocarlo |
| G1 lenta (~8 min) | G1 al final de cada iteración; G2 y comparación durante el desarrollo |
