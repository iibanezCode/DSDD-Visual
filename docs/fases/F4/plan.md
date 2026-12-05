# F4 · Visor: repo y núcleo — plan detallado (v1)

**Fase:** F4 del [plan v4](../../plan-dsdd-visual.md) (§5.7, §7, §9, §10, §11 G3/E2E, §12.6 F4). **Fecha del detalle:** 5 de diciembre de 2026.
**Estado:** detallado; **sin implementar**. Lo redacta Claude y lo implementa Codex. Por decisión explícita del usuario el proceso es **detalle con Claude e implementación con Codex, sin auditoría ni validación intermedia** (sin OpenCode, sin precomprobación obligatoria, sin puerta de OK del §12.3). Consecuencia: al terminar, F4 queda «implementada, no auditada»; el informe no puede declarar «OK» ni «validado», solo `cumple / no cumple / no verificado / pendiente-usuario` con evidencia propia.
**Repo de código:** DSDD-Visual (`/Users/igoribanez/Documents/Personal/DSDD-Visual`, rama `main`, **sin commits**; `docs/` y `fixtures/` sin seguimiento). **DSDD no se modifica en esta fase.**
**Productor del contrato:** DSDD, worktree `~/orca/workspaces/DSDD/visual-snapshot`, rama `visual-snapshot`, HEAD **`d598d18aa522a1152371d7b8d2ac8b72c1ed3383`** en la redacción de este plan (F3 **implementada, sin informe final y con su G1 completa aún en curso**; F2 y F3 **no auditadas**). Ver D1.
**Estimación:** 2–4 jornadas (confianza baja).

---

## 1. Propósito y alcance

Crear el visor como repo independiente, **sin interfaz gráfica todavía** (página mínima de estado), que:

1. **Localiza** el harness de DSDD y el producto, y si no puede, imprime un **informe** copiable y termina con código ≠ 0 (§7.3).
2. **Ejecuta** `snapshot` como subproceso con **timeout externo propio**, límites de tamaño y `PYTHONDONTWRITEBYTECODE=1`, sin aceptar nunca una salida truncada como válida.
3. **Valida** de forma mínima (versión y claves) y **rechaza antes de fusionar**.
4. **Fusiona por unidad de reemplazo** conservando lo último válido con `read_at` (§5.7/§7.2), según el contrato **real** de F3 (no el esbozo del plan v4: ver §3).
5. Corre un **ciclo sin solapamiento**, con backoff, «ciclo lento» y «Actualizar ahora».
6. Sirve por **HTTP solo en `127.0.0.1`** `/api/snapshot`, `/api/refresh` y una página mínima, con las defensas del §10.
7. Se instala con `uv tool install --editable` y se lanza sin argumentos desde la carpeta del producto.

**Fuera de alcance:** tablero y vistas (F5); navegador/Orca (F5); medición del ciclo completo de aceptación (F6); cualquier cambio en DSDD; filtros, historial, acciones; resolución del harness por enlace de skill (no verificada con un caso real, §2.1 D9).

---

## 2. Decisiones y restricciones

### 2.1 Decisiones de este detalle (no se reabren sin motivo técnico)

| # | Decisión | Motivo |
|---|---|---|
| D1 | **Fijación del contrato sin cierre previo.** `compat/dsdd.json` registra el SHA de DSDD con el que se copió el contrato y declara `"cierre": null, "auditado": false`; el visor no afirma que ese SHA esté validado. En S0 se compara el HEAD de `visual-snapshot` con `d598d18`: si **coincide**, es el pin; si **difiere**, `git diff --stat d598d18..HEAD` y, si toca `src/dsdd/snapshot*.py`, `src/dsdd/cli.py`, `reference/**` o `docs/snapshot.md`, el pin pasa a ser el nuevo HEAD y se recopia el contrato (S2); si solo toca tests/docs, se mantiene `d598d18`. Se anota cuál y por qué. Al final (S9) se repite la comparación una vez: si el HEAD cambió y el contrato con él, se recopia y se repite **solo** la prueba E2E. | F3 no está cerrada y su G1 sigue corriendo; puede recibir un fix. No se espera al informe ni se inventa un OK. |
| D2 | **El contrato real manda, no el esbozo del plan v4.** F4 consume `reference/snapshot-schema.json` del pin (tabla de diferencias en §3). Todo desacuerdo entre plan v4 y contrato real se resuelve a favor del contrato y se lista en el informe. | El esbozo del §5.2 era provisional (§5.2: «la forma definitiva se fija en F1»). |
| D3 | **Timeout externo seguro; `--budget` es solo un aviso interno.** El plazo `--budget` de `snapshot` **no cubre** el descubrimiento del producto (ocurre antes del temporizador), ni las lecturas de ficheros locales (no cancelables), ni el arranque de `uv` (`docs/snapshot.md`, «Pinned reads and their limits»; `hallazgos-para-F4.md` de F3). Por tanto: (a) `cycle_timeout = clamp(max(3 × intervalo, 30), 30, 600)` s es el **plazo duro externo** de todo el proceso; (b) el visor pasa explícitamente `--budget = max(1, floor(0,8 × cycle_timeout))` (24 s con el valor por defecto), de modo que el plazo interno venza **antes** que el externo y deje margen para arranque y descubrimiento (nunca se usa el 30 por defecto de DSDD, que coincidiría con el externo); (c) al vencer el plazo externo se mata **el grupo de procesos completo** (SIGTERM, 2 s, SIGKILL) y se descarta cualquier salida parcial. | El plan v4 ya fijaba máx(3 × intervalo, 30 s); aquí se reconcilia con el `--budget` real y con que `uv run` crea procesos hijos. |
| D4 | **Un solo intento por ciclo.** El visor no reintenta dentro de un ciclo ni usa el campo `retryable` para bucles: la cadencia la da el ciclo. `retryable` solo se muestra. La clase de fallo de **ciclo** (transitorio / persistente) se decide por **código de salida y causa del visor**, no por `retryable` de errores de componente (que son instantáneas parciales, no fallos de ciclo). | Los hallazgos ambiguos conservan `retryable: true` aunque sean estables (F2/F3): reintentar por ese campo sería un bucle. |
| D5 | **Clasificación de fallos de ciclo.** Transitorios (siguiente ciclo al intervalo normal, sin backoff): `visor-timeout`, exit 5 / `cycle-timeout`, error al lanzar el subproceso (`OSError`), salida demasiado grande, JSON ilegible o truncado. Persistentes (backoff hasta 60 s): exit 2 (entrada/manifiesto inválido), 3 (producto no identificable o ambiguo), 4 (error interno del harness), `schema-unsupported`, `contract-invalid`, `product-identity-changed`. Todos conservan la vista anterior. | §7.1. |
| D6 | **Arranque.** El primer ciclo es una **comprobación previa**: se enlaza el puerto (para fallar pronto si está ocupado), se ejecuta un ciclo, y si **no produce una instantánea válida** (aunque sea parcial) se imprime el informe y se sale con código ≠ 0 (mapa en §4.6). Si la produce, se imprime la URL y el servicio **no termina nunca** por errores de ciclo posteriores. El servicio termina solo por SIGINT/SIGTERM, y entonces **mata el grupo del subproceso en curso**. | §7.3, A2, A3. |
| D7 | **Sin dependencias de ejecución** (solo biblioteca estándar; `tomllib` para la config). Sin dependencias de desarrollo: `unittest`. Sin red en funcionamiento normal (A26). | §8, §9. |
| D8 | **Sin commits en DSDD-Visual en F4.** El repo no tiene commits y `docs/` y `fixtures/` son del usuario sin versionar; F0–F3 identificaron sus entregables con manifiesto SHA-256. F4 hace igual y **no hace `git add` ni commit**; el primer commit lo decide el usuario o el coordinador. Se añade un `.gitignore`. | Preservar cambios ajenos; el plan v4 (§12.5) permite commits «solo si hacen falta». |
| D9 | **Localización del harness:** `--dsdd`, luego `DSDD_ROOT`, luego `config.toml`. **No** se implementa resolución por enlace de skill: el caso real sigue en `PENDIENTE-USUARIO` (S4). `DSDD_ROOT` aquí es el **checkout del harness** (igual que lo lee DSDD en `version.py:13`); `DSDD_STATE_DIR` lo lee DSDD directamente. Al subproceso se le pasa `DSDD_ROOT` = el checkout resuelto, para que no haya dos. | Evita una heurística no probada. |
| D10 | **No se ejecuta G1 de DSDD en F4** (el plan v4 pedía reejecutarla «solo para confirmar que el SHA no cambió»): se sustituye por la comprobación barata de SHA y árbol (S0/S9), que prueba lo mismo sin 8 minutos de suite ni competir con la G1 de F3 en curso. | Verificación útil sin repetición. |
| D11 | **«Cambio de identidad»** (A2 del plan) se concreta así: (a) identidad de **producto** = `(product.root, product.name, product.docs_repo)`; si cambia respecto a la vista vigente, la instantánea se **rechaza** (`product-identity-changed`) y se conserva la vista completa; solo un reinicio del visor la restablece; (b) identidad de **proposal** no fiable = entrada `status: error` en `proposals` → se conservan su unidad y sus tasks marcadas obsoletas, sin tocar las demás. | El plan decía «cambio de identidad» sin definirlo; así es comprobable. |
| D12 | **Sin persistencia en disco**: la vista vive en memoria. El visor no escribe nada en repos, estado de DSDD ni en el checkout del harness. | A5, §10. |

### 2.2 Restricciones

| # | Restricción | Motivo |
|---|---|---|
| R1 | **DSDD intacto.** No se modifica ningún fichero de la worktree `visual-snapshot`, de `main` (`/Users/igoribanez/Documents/Personal/DSDD`, con sus sin-seguimiento `docs/data-model-consolidation-plan.md` y `dsdd/`) ni de `~/orca/workspaces/DSDD/DSDD-2` (rama `simplify-audit`, con cambios ajenos). El contrato se lee con `git show <sha>:<ruta>` (no del árbol de trabajo). Sin ramas ni worktrees nuevas. Si se descubre un defecto de contrato: **no se parchea**; va a `hallazgos-para-DSDD.md` (la enmienda `Fn.a` es del coordinador). | Cambios ajenos; §12.5. |
| R2 | **No interferir con la G1 de F3.** Antes de S8 se comprueba `pgrep -fl 'unittest discover'`. Si hay una G1 de F3 en curso, S0–S7 (que no invocan DSDD) se hacen igualmente y **S8 espera a que termine**; no se mata ni se pausa. No se ejecuta ninguna suite de DSDD ni herramienta de medición de DSDD-Visual (`fixtures/measure_*.py`) en F4. | Instrucción del usuario. |
| R3 | **Datos reales intactos.** No se lee ni escribe `~/.local/state/dsdd`, `~/.cache/dsdd` ni productos reales (FitOS). Todo fixture, estado, directorio de herramientas de `uv` y config de prueba vive en `/private/tmp/dsdd-visual-f4/` con `--root`/`DSDD_STATE_DIR` explícitos y `XDG_CONFIG_HOME` temporal. Solo se **hashea en lectura** el estado real antes y después. | Datos reales. |
| R4 | **Lista permitida en DSDD-Visual** (nuevo): `pyproject.toml`, `README.md`, `CLAUDE.md`, `AGENTS.md`, `.gitignore`, `src/**`, `tests/**`, `scripts/**`, `contract/**`, `compat/**`, `docs/api.md`, `docs/fases/F4/**`. **No tocar** `docs/` existente fuera de `F4/` (incluidos `plan-dsdd-visual.md` y `fases/estado.md`, del coordinador), ni `fixtures/**` existente (se reutiliza; si falta algo, un ayudante nuevo en `tests/support/`), ni `.DS_Store`. No se actualiza `~/Documents/CLAUDE.md` (§9 del plan: requiere confirmación). | Cambios ajenos |
| R5 | **Sin atribución a IA** en código, comentarios, documentos, informes ni mensajes. | Regla del usuario |
| R6 | **No debilitar ni saltar pruebas.** Sin `skip`/`expectedFailure` salvo precondición de entorno explícita que **falla con mensaje** (no se salta en silencio). | Línea base honesta |
| R7 | **Sin aprobación sin evidencia.** Lo no demostrado es `NO VERIFICADO`. No se escribe `cierre.md` ni se edita `estado.md`. | Decisión del usuario |
| R8 | **Red:** solo `uv` puede usarla, y solo para resolver dependencias de construcción o el warm-up (`--offline` primero; ver S8/S9). Ninguna otra descarga. El visor no abre sockets salientes. | A26, §9 |

### 2.3 Qué decide Codex sin consultar

Estructura interna de módulos (propuesta en §4), nombres internos, constantes de límites (con los mínimos de §4), forma exacta del informe dentro de §4.6, reparto en ficheros de prueba, nombres de evidencia. **Devuelve `bloqueado` con preguntas solo** ante contradicción real del plan o bloqueo de entorno. Toda desviación de §3–§5 se declara en el informe.

---

## 3. Contrato real consumido (diferencias con el plan v4)

El visor se escribe contra `reference/snapshot-schema.json` del pin. Diferencias relevantes frente al esbozo del plan v4 §5.2, que el código no debe suponer:

| Esbozo del plan v4 | Contrato real (pin `d598d18`) | Consecuencia en el visor |
|---|---|---|
| `components.X.ok: bool` | `components.X = {status: ok\|error\|not-implemented, errors[]}` para `product, proposals, tasks, sprints, plans, findings, operations, drafts` | Se usa `status`; `not-implemented` no se espera, pero se tolera como «desconocido». |
| Errores `{code, scope, message, retryable, component}` | Igual, `message ≤ 2000` | Se muestran; no se interpreta `retryable` (D4). |
| `consistency {stable, attempts, fingerprint}` | `{checked: true, stable, attempts, attempt_ms[], changed[]}` | `stable=false` → «posiblemente inconsistente»; `changed` visible; ABA y reescrituras con igual tamaño/mtime **no** se detectan (límite documentado en DSDD). |
| `phases.ready` | **No existe.** `phases = {total, completed, pending, blocked_by, current}`; `blocked_by` puede ser **`null`** (findings ilegibles) | `ready` es **desconocido**: la vista emite `phases.ready: null` y `ready_known: false`; **nunca se deduce** de `pending`/`blocked_by`. `blocked_by: null` → `blocked_by_unknown: true`; `{}` → conocido y vacío. Si una versión futura trae `ready` como lista de textos se pasa tal cual. |
| `blockers` array | `blockers: array\|null` con `kind ∈ {dependency, finding}` y `blockers_incomplete`; `action: object\|null` con `action_unknown` | `blockers: null` → **«bloqueos desconocidos»**, jamás `[]`. No hay `kind: unclassified` en el esquema: se tolera un `kind` desconocido pasándolo tal cual (lo decide F5). `action: null` con `action_unknown: true` → desconocida; con `false` → «sin acción». |
| tasks/proposals con `status` implícito | `tasks[].status` y `proposals[].status ∈ {ok, error}`; `error` lleva `error{}`; `proposals[].findings_status`; `tasks[].plan_status ∈ {ok, none, error}` | `plan_status: none` = ausencia válida de plan; `error` = fases desconocidas. Una proposal en error **no emite sus tasks**: sus tasks previas se conservan obsoletas (§5.2). |
| `findings`, `operations`, `opening` siempre arrays | cada uno `array\|null`; `opening[]` con `status`/`error` por entrada; `operations[].pending`, `.task = {key, accredited: true}\|null` | `null` = **lectura fallida de la colección** (se conserva con antigüedad); ausencia en un array **no nulo** = eliminación. |
| `proposals/tasks/findings/opening = null` cuando no hay alcance | `unavailable()` de `snapshot.py` pone las **cuatro** a `null` (proposals, tasks, findings, opening) y deja `operations` | **Alcance no identificado** (§5.2, regla M0). |
| `harness.commit` | `commit` y `dirty_hash` pueden ser `null` fuera de un checkout | Aviso de compatibilidad solo si ambos son conocidos y distintos. |

---

## 4. Diseño

### 4.1 Estructura del repo

```
DSDD-Visual/
├── pyproject.toml            # nombre dsdd-visual, Python ≥ 3.11, sin dependencias, script dsdd-visual
├── README.md · CLAUDE.md · AGENTS.md · .gitignore
├── compat/dsdd.json          # pin (D1)
├── contract/                 # copia del esquema, ejemplos y validador de pruebas + SHA256SUMS
├── scripts/sync_contract.py  # copia desde `git show <sha>:…` y --check
├── docs/api.md               # forma normativa de /api/snapshot (para F5)
├── src/dsdd_visual/
│   ├── cli.py · config.py · locate.py · runner.py · contract.py
│   ├── merge.py · cycle.py · server.py · report.py · static/ (página mínima)
└── tests/                    # unittest; tests/support/ (fakes de runner, fixtures, validador copiado)
```

`CLAUDE.md` y `AGENTS.md` del visor son cortos: propósito, estructura, comandos de prueba, reglas (solo lectura, loopback, `textContent`, no tocar DSDD, sin atribución a IA). La estructura de módulos es una propuesta (§2.3).

### 4.2 Configuración (`config.py`, §7.4)

Flags `--root`, `--dsdd`, `--state-dir`, `--interval`, `--port`; entorno `DSDD_ROOT` (checkout del harness), `DSDD_STATE_DIR`; fichero `$XDG_CONFIG_HOME/dsdd-visual/config.toml` (o `~/.config/…`) con `interval`, `port`, `dsdd`, `root`, `state_dir`. Precedencia: flag > entorno > fichero > defecto. Defectos: intervalo 10 s (rango 1–3600), puerto 8765 (0 permitido solo para pruebas; **si está ocupado: error con informe, sin saltar a otro**). **No existe opción de host**: la clave `host` (flag, entorno o fichero), cualquier clave desconocida o un valor fuera de rango → error de configuración (exit 2, mensaje claro). Sin sobrescritura de columnas.

### 4.3 Ejecución del subproceso (`runner.py`)

- Comando: `uv run --script <dsdd>/scripts/workflow.py [--root R] [--state-dir S] --json snapshot --budget B` (`--attempts` por defecto de DSDD, 3). Los flags globales **van antes** del subcomando (`docs/snapshot.md`). `cwd` = carpeta del producto. El ejecutable y los argumentos son una **lista** inyectable (las pruebas usan un `snapshot` falso; el valor de producción es el de arriba). `uv` se busca con `shutil.which`; si falta → fallo persistente `runner-unavailable` con informe.
- Entorno del hijo: el heredado más `PYTHONDONTWRITEBYTECODE=1`, `DSDD_ROOT` (D9) y `DSDD_STATE_DIR` solo si está configurado.
- **Plazo duro y limpieza (D3):** `start_new_session=True`; `stdout` y `stderr` se leen en hilos concurrentes (sin bloqueo por tubería llena); al vencer `cycle_timeout`: `killpg(SIGTERM)`, espera 2 s, `killpg(SIGKILL)`, `wait`; los hilos lectores se unen con plazo de 2 s y, si algún nieto retiene la tubería, se cierran los descriptores. El resultado del ciclo es `visor-timeout` y **no se parsea ningún byte** de la salida.
- **Límites:** `stdout` ≤ 16 MiB (al superarlo: matar el grupo y `output-too-large`), `stderr` ≤ 64 KiB retenidos (cabeza + cola con marca de recorte). Todo texto que acabe en el informe va truncado con indicación.
- **Clasificación del resultado:** exit 0 + JSON de instantánea → a validación; exit 5 con `{error, exit_code, code, retryable}` → transitorio; exit 2/3/4 con `{error, exit_code}` → persistente; exit ≠ 0 sin JSON interpretable, señal, o exit 0 con JSON que no es instantánea → `harness-failed` / `contract-invalid` con `stderr` en el informe.

### 4.4 Validación mínima (`contract.py`)

Antes de fusionar, y **solo** esto (la validación completa vive en las pruebas): `schema.name == 'dsdd.snapshot'`, `schema.version ∈ {0}` (conjunto soportado explícito; otra versión → `schema-unsupported`, con el valor visto), claves de primer nivel y tipos de contenedor (`object`/`array`/`null`) que la fusión usa, `status` ∈ enums que la fusión usa, `consistency` con sus claves, **unicidad** de `tasks.key`, `proposals.id`, `operations.id`, `findings.id`, `opening.ref` (duplicado → `contract-duplicate-key`, se rechaza **toda** la instantánea) e integridad referencial `tasks[].proposal ∈ proposals[].id` cuando `proposals` no es `null`. Campos desconocidos se **ignoran**. Una `harness.commit` distinta de la de `compat/dsdd.json` **no** rechaza: añade el aviso `compat-mismatch` en el estado.

### 4.5 Fusión por unidad (`merge.py`) — el núcleo

**Estado.** Una `View` inmutable por generación con: `product`, `components[nombre] = {status, errors, read_at, last_ok_at}`, `proposals`, `tasks`, `findings`, `operations`, `opening`, `consistency`, `last_complete_at` (última instantánea con **todos** los componentes `ok`), `generated_at` (del snapshot) y `read_at` (reloj **del visor**, ISO UTC, al aceptarla). Cada unidad lleva `read_at`, `stale: bool` y, si es obsoleta, `stale_since`. La edad se calcula en el consumidor con `read_at`; para operaciones se emite además `age_s_at_read` (el `age_s` del productor) y la edad viva es `age_s_at_read + (ahora − read_at)`. Nunca hay umbral de obsolescencia ni se atenúa/agrupa por tiempo (U16).

**Reglas** (`S` = instantánea aceptada, `V` = vista anterior):

| Regla | Condición | Efecto |
|---|---|---|
| **M0 · alcance no identificado** | cambia la identidad de producto (D11a); o `components.product.status != ok`; o `S.proposals is None` (caso `unavailable()`); o ciclo sin instantánea válida | **Se conserva `V` completa**, marcada desactualizada, con el informe del error. No se fusiona nada de `S` (salvo el estado del ciclo). Primer arranque: no hay `V` → es fallo de arranque (D6). |
| **M1 · colección no nula** | `S.<col>` es array | Es **autoritativa**: las unidades presentes reemplazan a las de `V`; las ausentes se **eliminan** (proposal entregada, task retirada, borrador congelado…), salvo M2–M5. |
| **M2 · colección nula** | `S.tasks`, `S.findings`, `S.operations` o `S.opening` es `null` | Lectura fallida: se **conserva** esa colección de `V` íntegra, `stale: true`, con los errores del componente a la vista. |
| **M3 · proposal en error** | `proposals[i].status == error` | Se conserva la unidad de `V` (título, sprints) obsoleta; **sus tasks** (que `S` no emite) se conservan obsoletas de `V`; las demás proposals y tasks se actualizan. Si no había `V`, solo se muestra la entrada de error. |
| **M4 · task en error** | `tasks[i].status == error` (con `state/commit: null`) | Se conserva de `V` solo la **etapa** (`state`, `commit`) con su `read_at` antiguo y `stage_stale: true` (U12), más el error. Sin `V`: etapa desconocida (columna «Otros»). Los **campos derivados** (blockers, action, phases, operations, phase_findings) se toman de `S` tal cual: `null` = **desconocido**, **no se conservan valores viejos como vigentes**. |
| **M5 · findings fallidos** | `blockers: null`/`blockers_incomplete: true`, `findings_status: error` o `S.findings is null` | Las tasks se actualizan (etapa nueva) con `blockers_known: false`; **jamás `[]`**. La zona global de hallazgos de `V` se conserva obsoleta (M2). |
| **M6 · derivados nulos** | `phases: null` con `plan_status: error`; `phases.blocked_by: null`; `action_unknown: true`; `sprints[].integrated/ready_to_test: null` | Se emiten con la marca de desconocido (`phases_known:false`, `blocked_by_unknown:true`, `action_known:false`; los sprints conservan `null`). `plan_status: none` es ausencia **válida**. `ready` siempre desconocido (§3). |
| **M7 · operaciones** | `S.operations` array con errores `operation/<…>` | Presentes reemplazan; las ausentes se eliminan **salvo** que el `scope` de un error nombre su registro (se conservan obsoletas); si el visor no puede mapear `scope` → id con seguridad, **conserva todas las ausentes** mientras el error persista (decisión conservadora, se documenta). Codex comprueba cómo forma `snapshot_derived.py` ese `scope` y lo fija con una prueba. `tasks[].operations: null` = vínculos desconocidos. |
| **M8 · borradores** | `S.opening is null` | Se conserva `V.opening` obsoleta y el estado muestra aviso con antigüedad (no «ninguna»). Entradas `status: error`: se conserva título/fecha previos si existen, marcados. |
| **M9 · orden** | siempre | Proposals en el orden de `S`; dentro de cada una, tasks en el orden de `S`; las tasks conservadas (M3) van en su orden previo dentro de su proposal. **El orden no depende del historial de inserción** (estable entre ciclos y reinicios, A9). |
| **M10 · estado** | siempre | `overall`: `ok` si todos los componentes `ok` y `stable`; `partial` si hay componentes en error, `stable=false` o unidades obsoletas; `failed` si el último ciclo no produjo instantánea aceptada. `stable=false` → `possibly_inconsistent: true` (se fusiona igual). `last_complete_at` solo avanza con instantáneas completas. |

**Aislamiento:** una unidad solo se modifica por datos de su propia clave; una prueba compara el hash canónico de cada unidad ajena antes y después de cada caso.

### 4.6 Ciclo, informe y servicio

**Ciclo (`cycle.py`).** Reloj y espera inyectables. El inicio del siguiente ciclo es `inicio_anterior + intervalo`; si el anterior duró más, empieza al terminar y se marca `slow` («ciclo lento (N s)»). **Nunca dos ciclos a la vez** (cerrojo + estado). Backoff solo tras fallo **persistente**: `intervalo × 2ⁿ` con tope 60 s (y no menos que el intervalo), vuelve al intervalo tras un éxito; los transitorios no lo aumentan. **`GET /api/refresh`:** si hay un ciclo en curso → `{"accepted": false, "reason": "running"}` sin efecto; si no, adelanta el siguiente ciclo a «ahora» → `{"accepted": true}`; mínimo 1 s entre ciclos adelantados (`reason: "too-soon"`). Es un `GET` con efecto interno acotado (no escribe en el producto).

**Informe (`report.py`, §7.3).** Markdown copiable, también en la página y en `/api/snapshot.report`. Contiene: qué se intentó (cwd, `--root`, variables relevantes, ruta del harness), candidatos (`product.yaml` en el cwd y un nivel por debajo, solo existencia, **para diagnóstico**, y la lista que el propio harness imprima en el exit 3), comando exacto, código de salida, `stdout`/`stderr` truncados **indicando el recorte**, versiones (visor, harness con commit —`git rev-parse HEAD` de solo lectura con plazo corto y `GIT_OPTIONAL_LOCKS=0`—, Python, `uv --version`), causas probables y siguiente paso, y aviso de solo lectura. **Escape:** en Markdown, las vallas de código usan una valla más larga que cualquier racha de acentos graves del contenido y se eliminan caracteres de control; en la página se pinta con `textContent`. Códigos de salida del visor al fallar el arranque: 2 configuración inválida, 3 producto no identificado o ambiguo, 4 error interno del harness, 5 plazo agotado, 6 harness o `uv` no encontrados, 7 esquema no soportado o contrato inválido, 8 puerto no disponible.

**Servicio (`server.py`, §10).** `ThreadingHTTPServer` enlazado a `127.0.0.1`; `timeout` de socket por petición (10 s) y cabeceras acotadas. **Solo `GET`**; cualquier otro método (incluidos `HEAD` y `OPTIONS`) → 405 con `Allow: GET`. Rutas **exactas**: `/`, `/static/status.js`, `/api/snapshot`, `/api/refresh`; todo lo demás (barras finales, `..`, `%2f`, listados, query en estáticos) → 404, sin redirecciones. `Host` obligatorio y ∈ {`127.0.0.1:<puerto>`, `localhost:<puerto>`} (con el puerto real; si no → 403, defensa contra DNS rebinding). `Origin` presente → debe ser `http://` + un Host permitido (incluido `null` → 403). **Política de `Origin` ausente (documentada en `docs/api.md`):** se acepta solo si `Sec-Fetch-Site` falta (herramientas locales como `curl`) o vale `same-origin`/`none`; `same-site` y `cross-site` → 403. Todas las respuestas llevan `Content-Security-Policy: default-src 'self'`, `X-Content-Type-Options: nosniff`, `Cache-Control: no-store`, `Referrer-Policy: no-referrer`, `Content-Type` con charset y **ninguna** cabecera CORS. Se publica **una generación por ciclo** (bytes JSON precalculados, reemplazo atómico). La página mínima y su JS usan `textContent`; sin `innerHTML`, `document.write`, `eval` ni scripts en línea.

### 4.7 `/api/snapshot` (normativo para F5; se documenta en `docs/api.md`)

`{ "generation": int, "published_at": ISO, "status": {overall, last_complete_at, last_cycle{started_at, duration_ms, ok, error_code, exit_code}, cycle_running, slow, interval_s, backoff_s, possibly_inconsistent, notices[{code, message}]}, "view": null | {…§4.5…}, "report": null | {kind, markdown} }`. `notices` incluye `compat-mismatch`, componentes obsoletos y ciclo lento. Codex fija los nombres exactos dentro de esta forma y los documenta; F5 los consume.

---

## 5. Orden de implementación y pruebas

### 5.1 Orden

**S0 · Admisión (barata, solo lectura).** Estado del repo: `git status` de DSDD-Visual (el árbol sin seguimiento del usuario), hash SHA-256 de los ficheros existentes de `docs/` y `fixtures/` (referencia de A10), HEAD y árbol de `visual-snapshot`, aplicar D1; hash en solo lectura del estado y caché reales de DSDD, y de `main` y `DSDD-2` (reutilizar `fixtures/fingerprint.py`); comprobar `pgrep -fl 'unittest discover'` (R2); versiones de Python y `uv`. No se ejecuta ninguna suite.
**S1 · Esqueleto y contrato.** `pyproject.toml`, estructura, `scripts/sync_contract.py` (copia desde `git show <sha>:` el esquema, `reference/snapshot-examples/**` y `tests/snapshot_schema_support.py` como `tests/support/contract_validator.py`, escribe `contract/SHA256SUMS` y `compat/dsdd.json`; `--check` re-verifica hashes contra los blobs del pin). `docs/api.md` (borrador).
**S2 · `contract.py` + `merge.py`** con sus pruebas (puras, sin procesos): lo más importante y lo más barato de probar.
**S3 · `runner.py`** con su prueba de plazo y procesos huérfanos.
**S4 · `report.py`, `config.py`, `locate.py`.**
**S5 · `cycle.py`** (reloj falso) y **S6 · `server.py`** con sus pruebas.
**S7 · CLI de arranque** (D6), apagado limpio, página mínima, `README`/`CLAUDE.md`/`AGENTS.md`/`docs/api.md` definitivos.
**S8 · E2E y instalación** (§5.3, §5.4). Espera a que termine la G1 de F3 si está en curso (R2).
**S9 · Cierre:** repetir la comparación de D1 (HEAD de DSDD) y la huella del entorno, manifiesto SHA-256, informes.

### 5.2 Pruebas G3 (sin navegador) — `tests/`

Los casos de fusión usan **los ejemplos copiados de DSDD** (`contract/examples`) como base y variantes derivadas por código; los de ciclo y servicio usan un `snapshot` falso (script o callable) y relojes falsos.

| ID | Prueba | Resultado esperado |
|---|---|---|
| F4-T01 | Todo ejemplo `valid/` y `partial/` pasa el validador de DSDD (copiado) **y** la validación mínima y se fusiona sin excepción | verde |
| F4-T02 | Cada ejemplo `invalid/` tiene una expectativa **a priori** en una tabla de la prueba: `runtime` (la rechaza `contract.py`) o `solo-productor` (invariante que solo comprueba el validador). Principio: `runtime` si afecta a versión, claves/contenedores, `status` o unicidad que usa la fusión; `solo-productor` si es un invariante interno de F2/F3. **Antes de fijar la tabla, Codex lee cada fichero**; las discrepancias con el principio se declaran en el informe, no se ajustan para que pasen | tabla completa y cumplida |
| F4-T03 | Versión no soportada | `schema-unsupported`; `merge` **no** se invoca (espía) |
| F4-T04 | Duplicados en `tasks.key`, `proposals.id`, `operations.id`, `findings.id`, `opening.ref`; E4 (mismo `id` en dos repos/proposals) **no** es duplicado | rechazo de toda la instantánea / aceptación respectivamente |
| F4-T05 | Campos desconocidos y `phases.ready` futuro | ignorados / pasado tal cual |
| F4-T06 | Mapa de resultados del runner: exit 0/2/3/4/5, señal, sin JSON, JSON truncado, exit 0 con objeto `error` | clase y código de D5 |
| F4-T10 | Merge: primer arranque sin `V` | vista = instantánea; `overall` correcto |
| F4-T11 | M4: fallo localizado de una task | etapa previa con `read_at` antiguo y `stage_stale`; derivados desconocidos; las demás tasks intactas |
| F4-T12 | Recuperación tras T11 | etapa nueva, `stale` limpio, `read_at` nuevo |
| F4-T13 | M1: desaparición con lectura correcta (proposal entregada, task, borrador congelado) | eliminadas |
| F4-T14 | M2/M3: ausencia por lectura fallida (colección `null`; proposal en error) | conservadas obsoletas con antigüedad |
| F4-T15 | M5: `findings` fallido (E17) | etapa actualizada; `blockers: null` → `blockers_known:false`; **nunca `[]`**; zona global obsoleta |
| F4-T16 | `tasks` ilegible tras un ciclo bueno | última etapa con antigüedad, marcada obsoleta |
| F4-T17 | M0: cambio de identidad de producto; `proposals: null` (`unavailable()`) | vista anterior completa conservada y marcada; estado `failed`/aviso |
| F4-T18 | M6: `phases: null` por `plan_status: error` frente a `none`; `blocked_by: null` frente a `{}`; `ready` desconocido; `action_unknown`; sprints `null` | desconocido ≠ vacío en cada caso; sin `ready` deducido |
| F4-T19 | M7: operaciones (edad viva = `age_s_at_read` + transcurrido; ausentes eliminadas / conservadas según el error; `scope` real de `snapshot_derived.py`); M8 borradores | según reglas |
| F4-T20 | Aislamiento por unidad: tras cada caso T10–T19, hash canónico de las unidades no afectadas | idéntico |
| F4-T21 | M9/M10: orden estable (incluido reinicio y E8 con fechas invertidas); `stable=false` → `possibly_inconsistent`; `last_complete_at` no avanza con parciales; `compat-mismatch` | según reglas |
| F4-T30 | Runner: argumentos exactos (flags globales antes del subcomando, `--budget` derivado, `cwd`), entorno con `PYTHONDONTWRITEBYTECODE=1` y `DSDD_ROOT`; tabla `cycle_timeout`→`budget` para intervalos 1, 10, 100, 1000 (`budget < timeout` siempre; `budget ≤ 600`) | exacto |
| F4-T31 | **Plazo externo con nietos:** `snapshot` falso que lanza un nieto `sleep` y se cuelga (también uno que **no lee `stdin`** y otro que llena `stderr`) | `visor-timeout` en ≈ `cycle_timeout`; **ningún PID del grupo vivo** (`os.kill(pid, 0)`, hasta 5 s); ningún hilo lector vivo; nada de la salida parcial se parsea |
| F4-T32 | Salida > límite; `stderr` > límite | grupo muerto + `output-too-large`; cabeza/cola con marca de recorte |
| F4-T33 | Plazo interno vence primero (`--budget`) y devuelve exit 5 | transitorio, vista conservada, sin backoff |
| F4-T40 | **Sin solape:** `snapshot` lento con ráfaga de `/api/refresh` y ciclos disparados a la vez | concurrencia máxima observada = 1 |
| F4-T41 | Intervalo configurable y cadencia inicio-a-inicio; «ciclo lento» | según reloj falso |
| F4-T42 | Backoff persistente: n=0…, tope 60 s, vuelve al intervalo tras éxito; transitorios no lo aumentan; intervalo > 60 | secuencia exacta |
| F4-T43 | Refresco: en curso → `running` sin efecto; ocioso → adelanta; < 1 s → `too-soon` | según §4.6 |
| F4-T44 | Un ciclo fallido (cada clase de D5) conserva la vista y actualiza solo el estado; el servicio sigue vivo | vista idéntica |
| F4-T45 | Arranque: producto ausente (E14), dos candidatos (E13), manifiesto inválido (E15), puerto ocupado, `uv`/harness ausente | informe + exit del mapa §4.6; sin servicio |
| F4-T46 | Tras identificar el producto, E15 y exit 3/4 **no terminan** el servicio; informe en `/api/snapshot.report`; backoff | proceso vivo |
| F4-T47 | SIGTERM/SIGINT durante un ciclo | proceso termina y el grupo del subproceso muere (PID comprobado) |
| F4-T50 | Enlace solo a `127.0.0.1`; `host` por flag, entorno y fichero rechazado | `server_address`; exit 2 |
| F4-T51 | `Host`: ausente, puerto erróneo, `evil.example`, `localhost:<p>` y `127.0.0.1:<p>` | 400/403 y 200 |
| F4-T52 | `Origin`: propio, ajeno, `null`, ausente con `Sec-Fetch-Site` ausente / `same-origin` / `none` / `same-site` / `cross-site` | según §4.6 |
| F4-T53 | Métodos `POST`, `PUT`, `DELETE`, `HEAD`, `OPTIONS`, `TRACE` | 405 + `Allow: GET` |
| F4-T54 | Rutas fuera de las previstas: `/x`, `/api/snapshot/`, `/static/../x`, `/%2e%2e/`, `/static/`, directorio | 404; sin redirección ni listado |
| F4-T55 | Cabeceras de **toda** respuesta (200, 403, 404, 405); sin `Access-Control-*` | presentes/ausentes |
| F4-T56 | Cliente lento o con cabecera enorme no bloquea a otro ni al ciclo | 400/timeout acotado |
| F4-T57 | Contenido de `/api/snapshot` con ciclo en curso y tras fallo; una sola generación por ciclo | forma de §4.7 |
| F4-T58 | Página y JS: sin `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `<script>` en línea (búsqueda en `src/**/static`) | 0 coincidencias |
| F4-T60 | Informe: contiene **todos** los elementos de §4.6 en E13, E14 y E15; truncado con indicación; vallas seguras; textos con `<script>`, acentos graves, caracteres de control y 1 MiB de `stderr` | completo, escapado, acotado |

**Intermitencia (F4-A1):** los ficheros de pruebas con hilos, relojes o procesos (`test_runner*`, `test_cycle*`, `test_server*`, arranque) se ejecutan **3 veces seguidas** y deben dar el mismo resultado; no se repite la suite completa para esto.

### 5.3 E2E (una sola prueba, `tests/e2e/`)

Un fixture **real** construido con el generador existente (`fixtures/build_fixture.py` / `build_f2_fixture.py`, preset `small` o `custom`; `e19` solo si su construcción es barata, sin que sea requisito) en `/private/tmp/dsdd-visual-f4/e2e` con `--root`, `DSDD_STATE_DIR` y `DSDD_HOOK_STATE` temporales, y el `snapshot` **real** de DSDD ejecutado por el runner de producción (`uv run --offline --script`; si la caché de `uv` no está caliente, un único warm-up con red, registrado). Precondición explícita: HEAD de DSDD == `compat/dsdd.json` (si no, **falla con mensaje**, no se salta). Comprueba en `/api/snapshot`: producto, proposals, tasks y estados esperados según el `fixture.json` del generador (no se re-derivan con la misma lógica que se prueba), `harness.commit == compat`, `consistency.checked == true`, y con una mutación real posterior de DSDD (p. ej. un finding) tras un segundo ciclo, el cambio aparece. Comprueba que **no hay escrituras**: hash de contenido de docs, repos, `state/` y número de ficheros de `operations/` antes/después de los ciclos (reutilizar `fixtures/check_snapshot_readonly.py` o su lógica), y que el checkout de DSDD no gana `__pycache__` ni cambia `git status`. Registra la duración de 5 ciclos consecutivos como **dato informativo** (no criterio; la medición de aceptación es de F6) en `evidencia/e2e/ciclos.json`.

### 5.4 Instalación (F4-A8)

En `/private/tmp/dsdd-visual-f4/install`: `UV_TOOL_DIR`, `UV_TOOL_BIN_DIR` y `XDG_CONFIG_HOME` temporales (no se toca `~/.local/bin` ni la caché de herramientas del usuario); `uv tool install --editable /Users/igoribanez/Documents/Personal/DSDD-Visual` con `--offline`; si falla por no tener `setuptools` en caché, **un** reintento con red (registrado; la prueba de caché vacía es de F6). Desde la carpeta del producto de prueba, `dsdd-visual` **sin argumentos** (con `DSDD_ROOT` y `DSDD_STATE_DIR` en el entorno, o con `config.toml` temporal) imprime la URL y `/api/snapshot` responde; se termina con SIGTERM y se comprueba que no quedan procesos. Instalación **limpia** para G3: venv nuevo + instalación editable y la suite completa en él (F4-A1).

### 5.5 Economía de verificación

Cada verificación se ejecuta **una vez por iteración**, salvo lo que este plan manda repetir (3 × ficheros con hilos/procesos). No se ejecuta G1 de DSDD (D10), ni mediciones, ni navegador. Las pruebas puras (contrato, fusión, informe, configuración) corren en segundos y son la parte con más valor de F4; las de procesos y red usan puertos efímeros (`0`) y tiempos pequeños inyectados.

---

## 6. Criterios de aceptación

La autoverificación la hace Codex y el informe lo dice así. Cada criterio nombra comando y resultado.

| ID | Criterio | Verificación | Evidencia |
|---|---|---|---|
| **F4-A1** | **Suite G3 en instalación limpia, sin intermitencias.** `python -m unittest discover -s tests -v` en un venv nuevo con instalación editable: 0 fallos, errores y saltos; IDs listados; los ficheros con hilos/procesos dan lo mismo en 3 ejecuciones consecutivas. | 1 × suite + 3 × ficheros de §5.2 | `g3/run-final.{txt,exit}`, `g3/ids.txt`, `g3/run-{1,2,3}.txt` |
| **F4-A2** | **Fusión.** T10–T21 pasan: primer arranque, fallo localizado, recuperación, desaparición vs lectura fallida, identidad (D11), `findings` fallido, `tasks` fallido, derivados desconocidos (`blocked_by: null`, `ready`), sin mezclar unidades. | `tests/test_merge*.py` | `g3/`, `merge/casos.md` |
| **F4-A3** | **Rechazo antes de fusionar y vista conservada.** T02–T06, T44: versión no soportada, duplicados y contrato inválido no llaman a `merge`; todo ciclo fallido conserva la vista; la tabla `runtime`/`solo-productor` está completa y sus discrepancias declaradas. | idem | `g3/`, `contrato/tabla-invalidos.md` |
| **F4-A4** | **Ciclo y plazo externo.** T30–T33, T40–T47: nunca dos ciclos; intervalo configurable; backoff hasta 60 s y reinicio tras éxito; refresco sin efecto si hay ciclo; **plazo externo mata el grupo completo, incluidos nietos, sin PID vivo ni hilos lectores**, aunque `--budget` no se cumpla; salida truncada nunca se acepta; apagado limpio. | idem + comprobación por PID | `g3/`, `ciclo/pids.json` |
| **F4-A5** | **Seguridad del servicio.** T50–T58: solo `127.0.0.1` sin opción de host, `Host` con puerto, `Origin` y política de `Origin` ausente, 405, 404, sin listado, límites, cabeceras en toda respuesta, `grep` de la página sin API de HTML; **cada punto con su prueba**. | idem + búsqueda | `g3/`, `servicio/matriz.md` |
| **F4-A6** | **Informe de error.** T45, T46, T60: contiene todos los elementos del §4.6, escapado y acotado; E13/E14/E15 lo producen con el exit esperado; tras identificar el producto no se termina. | idem | `g3/`, `informes/{e13,e14,e15}.md` |
| **F4-A7** | **E2E con DSDD real.** §5.3: tasks y estados esperados según `fixture.json`, `consistency.checked`, mutación reflejada, **cero escrituras** (hash de contenido), checkout de DSDD sin cambios. | prueba E2E | `e2e/` |
| **F4-A8** | **Instalación.** §5.4: `uv tool install --editable` y `dsdd-visual` sin argumentos desde la carpeta del producto de prueba; sin procesos residuales; efectos de red registrados. | procedimiento de §5.4 | `instalacion/` |
| **F4-A9** | **Contrato copiado y compat.** `scripts/sync_contract.py --check` coincide con los blobs del pin; `compat/dsdd.json` declara SHA, hashes, `cierre: null`, `auditado: false`; `docs/api.md` describe `/api/snapshot` y la política de `Origin`. | `--check`, lectura | `contrato/sync.txt` |
| **F4-A10** | **Aislamiento y preservación.** Antes/después **idénticos** (hash de contenido): `main`, `DSDD-2`, worktree `visual-snapshot` (HEAD y `git status`), estado y caché reales de DSDD, y los ficheros existentes de `docs/` (fuera de `F4/`) y `fixtures/` de DSDD-Visual; sin ramas, worktrees ni commits nuevos; efectos fuera de los repos listados (`/private/tmp/dsdd-visual-f4`, herramientas de `uv`). | huellas S0 vs S9 | `entorno/{antes,despues,comparacion}.txt` |
| **F4-A11** | **Entregables.** `informe-implementacion.md` y `hallazgos-para-F5.md` presentes; `grep` de atribución a IA en todo lo entregado = 0; toda carpeta de evidencia citada existe; manifiesto SHA-256 de los entregables; el informe **no** contiene «OK» ni «validado» y dice que no ha habido auditoría ni cierre de F2/F3. | `grep`, `shasum -a 256 -c` | `manifiesto-sha256.txt` |

**Entorno del usuario (no bloquea F4):** siguen `PENDIENTE-USUARIO` el protocolo manual de S1 (antes de F5), el caso real de S4 (producto DSDD real y resolución por skill), la integración de la rama de DSDD y el posible conflicto de `docs/workflow.md` con `DSDD-2`.

---

## 7. Qué hereda F4 y no corrige (se declara)

| Origen | Limitación | Tratamiento en F4 |
|---|---|---|
| F2/F3 | **No auditadas.** F2: A4, A5, A7, A9, A10, A13 «no verificado íntegramente» y A8 «no cumple»; F3 sin informe final y con G1 en curso | F4 no las revalida ni las da por buenas. El E2E es el primer uso independiente del contrato; el informe dice que descansa sobre código no auditado. Cualquier discrepancia → `hallazgos-para-DSDD.md`, sin parche. |
| F2 | `phases.blocked_by: null` ante findings desconocidos; `phases.ready` no existe | M6 y §3: desconocido, nunca vacío ni deducido. |
| F3 | `--budget` no es un límite absoluto (descubrimiento y ficheros locales fuera) | D3: plazo externo con grupo de procesos. |
| F3 | `stable` solo significa «sin cambio observado»; ABA no detectada | `possibly_inconsistent` se muestra, `stable=true` no se presenta como coherencia garantizada. |
| F2/F3 | Findings ambiguos históricos con `retryable: true` estable | D4: sin bucles por `retryable`. |
| F2 | Sin obsolescencia ni causa de confirmación de `deliver` | Sin umbral ni rótulo (U14, U16). |

---

## 8. Qué recibe Codex y qué entrega

**Recibe:** este `plan.md`; el [plan v4](../../plan-dsdd-visual.md) (§5.6–§5.7, §7, §9, §10, §11, §12.6 F4); `docs/fases/F3/{plan.md,hallazgos-para-F4.md}` y `F2/hallazgos-para-F3.md`; `docs/snapshot.md` y `reference/` del pin en DSDD; `fixtures/` de DSDD-Visual (`README.md`, generadores, `fingerprint.py`, `check_snapshot_readonly.py`).

**Hace:** S0–S9 en orden (contrato y fusión primero); trabaja solo en DSDD-Visual dentro de la lista de R4 y en `/private/tmp/dsdd-visual-f4/`; aplica R1–R8; no pide permiso para trabajo reversible dentro de esos límites.

**Entrega** (en `DSDD-Visual/docs/fases/F4/`, más el código en la raíz del repo):
- `informe-implementacion.md`: resumen; pin de DSDD (SHA, decisión D1 y por qué) y huella del visor (manifiesto); ficheros creados; por paso S0–S9 comandos y resultados con enlace a evidencia; tabla F4-A1…A11 con `cumple / no cumple / no verificado / pendiente-usuario`; diferencias plan v4 ↔ contrato real encontradas (§3 ampliada); tabla `runtime`/`solo-productor`; desviaciones; cobertura no demostrada; efectos fuera del repo. **Sin «OK» ni «validado»**; indica que no hubo auditoría y que F2/F3 no están cerradas.
- `hallazgos-para-F5.md`: forma de `/api/snapshot`, qué es «desconocido» (`blockers_known`, `phases_known`, `ready_known`, `blocked_by_unknown`, `action_known`, sprints `null`), `stale`/`stage_stale`/edad viva de operaciones, `notices`, límites del visor, política de `Origin`.
- `hallazgos-para-DSDD.md` **solo si** hay discrepancias de contrato halladas (citando fichero y línea del pin).
- `evidencia/` (solo carpetas citadas en §6, que existan), `manifiesto-sha256.txt`.
- Código del visor, `docs/api.md`, `compat/dsdd.json`, `contract/`.

## 9. Estructura de evidencia (solo lo que se crea)

```
DSDD-Visual/docs/fases/F4/
├── plan.md                      # este documento
├── informe-implementacion.md · hallazgos-para-F5.md · [hallazgos-para-DSDD.md]
├── manifiesto-sha256.txt
└── evidencia/
    ├── entorno/{antes,despues,comparacion}.txt
    ├── g3/{run-final.txt,run-final.exit,ids.txt,run-1.txt,run-2.txt,run-3.txt}
    ├── merge/casos.md · contrato/{tabla-invalidos.md,sync.txt}
    ├── ciclo/pids.json · servicio/matriz.md · informes/{e13,e14,e15}.md
    ├── e2e/{resultado.txt,ciclos.json,fingerprint-antes-despues.txt}
    └── instalacion/{install.txt,arranque.txt}
DSDD-Visual: pyproject.toml · README.md · CLAUDE.md · AGENTS.md · .gitignore · compat/ · contract/
  · scripts/sync_contract.py · docs/api.md · src/dsdd_visual/** · tests/**
```
