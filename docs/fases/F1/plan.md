# F1 · DSDD: contrato y núcleo de `snapshot` — plan detallado (v1)

**Fase:** F1 del [plan v4](../../plan-dsdd-visual.md) (§12.6). **Fecha del detalle:** 5 de diciembre de 2026.
**Estado:** detallado; **sin implementar ni validar**. Redactado por Claude (paso 1 del bucle de §12.2). Lo implementa Codex (paso 3) y lo valida OpenCode (paso 4). No hay OK de F1 hasta que exista un informe de validación con evidencia (§12.3).
**Repos:** DSDD (rama y worktree dedicadas; **aquí sí se cambia código**) y DSDD-Visual (solo herramienta de comparación y evidencia).
**Estimación del plan:** 2–4 jornadas (confianza baja).

---

## 1. Propósito y alcance

F1 crea el **comando `snapshot` de solo lectura** de DSDD con su **contrato experimental versionado** y su **marco de fronteras de error**, y lo alimenta con las fuentes más simples y baratas: producto/manifiesto, proposals, tasks (etapa) y sprints. Todo lo demás se emite como **desconocido** de forma explícita (nunca como vacío).

**Dentro de alcance**
1. Subcomando `workflow.py … --json snapshot`, **registrado como solo lectura** (no crea registros de operación).
2. **Esquema versionado ejecutable** (`schema.version = 0`, `experimental = true`) con ejemplos **válidos, parciales e inválidos** y un validador en las pruebas.
3. **Marco de errores**: por fuente y alcance, tipado, con `retryable`; distingue lectura fallida de ausencia válida; los errores de programación **no** se convierten en datos.
4. Identificación del harness: `version`, `commit`, `local_changes`, `dirty_hash`.
5. Fuentes: producto, proposals (título, `opened`, orden explícito), tasks (etapa, commit, prioridad, `depends_on`, pertenencia a sprint), sprints (conteos, `ready_to_test`, nota de cancelada).
6. Pruebas G2 nuevas, regresión G1 completa, comparación con `status` sobre los fixtures de F0, no escritura, inyección de fallos, documentación del contrato.

**Fuera de alcance (no implementar aunque sea tentador)**
- Hallazgos, bloqueos, acciones, fases, operaciones y borradores → **F2**. En F1 se emiten como `not-implemented` / `null` (§6).
- Huella de coherencia, SHA fijados, reintentos, caché, concurrencia, medición de rendimiento → **F3**.
- Cualquier cambio en `status`, `validate` o el resto de comandos (la optimización de `status` es F3b opcional).
- El visor (F4+), la opción `--attempts`, el rótulo `confirmation`, cualquier umbral de obsolescencia.

---

## 2. Autorización, restricciones y decisiones libres

### 2.1 Autorización vigente

El usuario autorizó ejecutar los ciclos secuenciales y avanzar fase a fase tras un OK, sin nueva aprobación para ramas, worktrees y trabajo reversible, y sin tope fijo de iteraciones KO. **No cubre:** integrar la rama en el `main` de DSDD, acciones irreversibles, ni la evidencia del entorno del usuario (§14). La autorización consta aquí por comunicación del coordinador.

### 2.2 Restricciones realmente necesarias

| # | Restricción | Motivo |
|---|---|---|
| R1 | **No tocar** el árbol de trabajo de DSDD `main` (`/Users/igoribanez/Documents/Personal/DSDD`: ni versionado ni sin seguimiento `docs/data-model-consolidation-plan.md`, `dsdd/`), ni la worktree `~/orca/workspaces/DSDD/DSDD-2` (rama `simplify-audit`, con `docs/workflow.md` y `reference/roles.md` modificados y `docs/skills-roles-model.md` sin seguimiento), ni las ramas existentes (`main`, `DSDD-2`, `simplify-audit`, `origin/main`, y la rama `DSDD` del repo anidado). Todo el trabajo de código ocurre en una **worktree nueva** sobre una **rama nueva**. | Cambios del usuario sin commitear |
| R2 | **Cero cambio de comportamiento en comandos existentes.** `cli.py` solo admite **adiciones** (subparser, `_read_only`, `_dispatch`); `status`, `validate` y los demás deben producir salidas y códigos idénticos. | El resto de skills dependen de ellos |
| R3 | **El comando `snapshot` no escribe nada**: ni `operations/`, ni locks, ni borradores, ni repos, ni `__pycache__` en el checkout (se ejecuta con `PYTHONDONTWRITEBYTECODE=1`). | Solo lectura |
| R4 | **No tocar** `~/.local/state/dsdd`, `~/.cache/dsdd` ni productos reales (FitOS). Todo fixture usa `--state-dir`/`DSDD_STATE_DIR` temporales. | Datos reales |
| R5 | **Ninguna atribución a IA** en código, comentarios, documentación, informes ni mensajes de commit (autoría del usuario: la identidad Git ya configurada en el repo, `Igor Ibañez`). | Regla del usuario |
| R6 | **No debilitar ni saltar pruebas** existentes; no «arreglar» nada fuera del alcance; no añadir dependencias de ejecución (DSDD depende solo de PyYAML 6.0.3). | Línea base honesta |
| R7 | **No duplicar reglas de negocio de DSDD**: reutilizar `workspace.discover`, `proposals.*`, `tasks.task_status`, `proposals.sprint_groups`; las derivaciones nuevas (conteos de sprint) aplican la misma regla que `queries.sprint_progress` y se prueban contra `status`. | Evitar estados incoherentes con el harness |
| R8 | **Sin aprobación sin evidencia:** criterio sin evidencia enlazada = `NO VERIFICADO`; lo del usuario = `PENDIENTE-USUARIO`. | Plan §12.3 |

### 2.3 Decisiones técnicas que Codex resuelve sin consultar

Nombres de módulos y funciones internas; estructura del marco de errores (clase, decorador o función); cómo se serializa la salida; forma exacta de los mensajes de error y su truncado; mapeo `retryable` (con la tabla de §6.5); formato del hash `dirty_hash`; forma del validador de esquema de pruebas (siempre en la biblioteca estándar); organización de las pruebas y de los fixtures **dentro** de las pruebas de DSDD; cómo construir los fixtures de comparación con el generador de F0; orden de implementación dentro de §7 mientras se respete «contrato primero»; nombres de ficheros de evidencia; formato de commits (siguiendo el estilo del historial: `feat:`, `test:`, `docs:` con descripción en español).

### 2.4 Cuándo escalar al usuario

Bloqueo real de entorno, contradicción entre criterios que Claude no resuelva, o acción irreversible no cubierta. **No** por decisiones técnicas ni por KO repetidos.

---

## 3. Lecciones de F0 incorporadas (resultados de la validación de OpenCode y la evidencia)

| Lección real de F0 | Consecuencia en F1 |
|---|---|
| **S6/C5:** el barrido con `finding` real dio **125/179 lecturas mixtas** (commit anterior de una task con el bloqueo nuevo) y el ABA y las escrituras entre lecturas no se detectan con una huella simple | F1 **no ofrece coherencia**: `consistency` = `{"checked": false}`. El contrato y la documentación lo dicen sin ambigüedad, el visor (F4) no puede tratar una salida de F1 como consistente, y **ninguna prueba de F1 afirma estabilidad**. Se documenta qué lecturas de F1 usan refs móviles dentro de funciones reutilizadas del harness (insumo para F3). |
| **S6/C4:** un registro de operación **truncado** hace fallar `status` entero (35/166, exit 2, `Invalid local state … Expecting value`) | El marco de errores se prueba con **estado malformado inyectado**: `propose.yaml` ilegible, `plan.yaml` malformado en el commit de una task, registro de release ilegible. Además se demuestra que un `operations/*.json` truncado **no** afecta a `snapshot` de F1 (no lo lee todavía; F2 lo leerá aislado) mientras `status` falla (caracterización). |
| **S5:** la confirmación de selección y la de cierre se persisten como `blocked` indistinguibles sin leer texto | Fuera de F1; se menciona para que F1 **no** invente tipos de operación. |
| **S4:** `workspace.discover` depende del registro, del repo y del cwd; con varios productos exige `--root`; `product.yaml` prevalece desde HEAD; no hay profundidad fija | F1 **reutiliza `workspace.discover` tal cual**; no añade búsqueda propia. Errores de descubrimiento = error global con el exit code del harness (3). |
| **Generador F0:** `custom` acepta dependencias solo en el mismo repo, repo por paridad del ID, hallazgos ambiguos no generados, interrupciones/`planning`/refs extra sintéticos | La comparación con `status` se hace sobre los presets que existen; los casos que no se pueden generar quedan como **cobertura declarada**, no se afirman. |
| **F0-V1-01:** la línea base se hizo en un clon + worktree vinculada al clon, no en una worktree registrada en DSDD | **F1 usa una worktree registrada** en el repo de DSDD sobre una **rama nueva** (§5). |
| **F0-V1-02:** las suites G1 corrieron con carga concurrente | **En F1 la suite G1 se ejecuta sola** (sin fixtures ni sondas en paralelo); si hay carga, se registra. |
| **F0-V1-04:** la evidencia de rechazo no mostraba la ruta probada | Toda prueba negativa guarda **entrada, comando, salida y código**. |
| **G1 de F0:** 158 pruebas, 0 fallos, ~460–555 s | Línea base de F1: **158 `OK`** sobre `8b2a58b`; G1 tarda ~8–9 min, así que se ejecuta completa **al final de cada iteración** y no tras cada cambio. |
| **`.pth` editable** del venv de DSDD apunta al `src` del árbol principal | Comprobar `dsdd.__file__` bajo la worktree nueva antes de cualquier prueba (importa para G1 y G2). |
| **S1 manual / S4 real:** `PENDIENTE-USUARIO` | F1 no depende de ellos y **no los da por resueltos**. |

---

## 4. Contexto verificado (solo lectura, 5-dic-2026)

| Hecho | Evidencia |
|---|---|
| DSDD `main` en `8b2a58b5ae3cf92352866833d7c455b54770070e` (= `origin/main`); estado: `?? docs/data-model-consolidation-plan.md`, `?? dsdd/`; ninguna worktree ni rama creada por F0 | `git status`, `git worktree list`, `git branch -a -vv` |
| Ramas existentes (**no reutilizar nombres**): `main`, `DSDD-2`, `simplify-audit`, `origin/main` | idem |
| Worktrees registradas: principal y `~/orca/workspaces/DSDD/DSDD-2`. **Aviso de sistema de ficheros no sensible a mayúsculas:** `~/orca/workspaces/DSDD/DSDD` es la worktree del repo anidado `dsdd/` (se ve como `~/orca/workspaces/dsdd/DSDD`); **no usar ese nombre** | `ls ~/orca/workspaces/DSDD`, `git -C DSDD/dsdd worktree list` |
| `cli.py`: `_read_only` (`:134-139`) decide qué comandos no crean operación; `_dispatch` (`:188-192`) enruta `status`/`validate`; el subparser de `status`/`validate` en `:79-85`; `main` (`:319-333`) captura `DSDDError`, `OSError`, `UnicodeError`; **una excepción de otro tipo hoy termina con traza de Python** (código 1, no 4); el código de salida sale de `exit_code`, de `state ∈ {blocked, approval-required, waiting-role}` (3) o de `valid` (2) | lectura de `cli.py` |
| `_print` (`cli.py`): sin `--json` imprime un caso especial si el resultado contiene **`recommended` y `tasks`** (texto de `status`), `matrix`, o `text`; si no, JSON. El resultado de `snapshot` **no debe** contener esas claves de nivel superior ni `state`, `valid`, `exit_code` salvo en error | idem |
| Funciones reutilizables: `workspace.discover/load`, `proposals.frozen(product, ref, at=…)`, `proposals.delivered`, `proposals.sprint_groups(data, tasks)`, `tasks.task_status(product, proposal, task, repo)`, `version.current()/checkout()` | lectura |
| `queries.status` ordena las proposals de forma alfabética (`proposals.py:75-79`) y las tasks por `-priority` con orden estable; llama a `tasks.blockers` (cuadrático; **F1 no lo usa**) | lectura |
| Tests: `unittest`, 25 ficheros `tests/test_*.py`, sin `__init__.py`; patrón de fixture en `tests/test_workflow.py` (3 repos temporales, `setup`, `propose`, `plan`…) | lectura |
| Línea base G1 (F0): 158 pruebas `OK` ×4 ejecuciones (clon: 468,7 y 555,0 s; worktree vinculada: 541,4 y 485,9 s; auditor, sola: 462,7 s) | `docs/fases/F0/evidencia/baseline/`, `auditoria-opencode.md` |
| Material F0 reutilizable: `fixtures/build_fixture.py` (presets `small`, `e19`, `delivery`, `barrier`, `custom`), `normalize_status.py`, `verify_fixture.py`, `fingerprint.py`, `probe_fresh_harness.py` | `DSDD-Visual/fixtures/` |
| Estado administrativo del ciclo: **no existe `cierre.md` de F0 ni `docs/fases/estado.md`**; el informe de validación de F0 se llama `auditoria-opencode.md` | `ls docs/fases` |

Codex reconfirma estos hechos en la admisión (§7, S0) y registra las diferencias.

---

## 5. Entorno, rutas y aislamiento

```sh
DSDD_MAIN=/Users/igoribanez/Documents/Personal/DSDD
VISUAL=/Users/igoribanez/Documents/Personal/DSDD-Visual
BASE_SHA=8b2a58b5ae3cf92352866833d7c455b54770070e
F1_BRANCH=visual-snapshot
F1_WT=/Users/igoribanez/orca/workspaces/DSDD/visual-snapshot      # worktree REGISTRADA en DSDD (no usar el nombre «DSDD»)
F1_SCRATCH=/private/tmp/dsdd-visual-f1                            # fixtures, estados, salidas voluminosas
PY=$DSDD_MAIN/.venv/bin/python                                    # solo como intérprete (PyYAML 6.0.3); ver comprobación de import
```

**Crear la worktree y la rama** (reversible; es el único cambio en el `.git` de DSDD, autorizado):
`git -C $DSDD_MAIN worktree add -b $F1_BRANCH $F1_WT $BASE_SHA`. Si el nombre de rama o ruta ya existe, elegir otro que no coincida con los de §4 y registrarlo.

**Entorno de toda ejecución de DSDD en F1:**

```sh
env DSDD_STATE_DIR=$F1_SCRATCH/state-<ctx> DSDD_HOOK_STATE=$F1_SCRATCH/hooks-<ctx> \
    TMPDIR=$F1_SCRATCH/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$F1_WT/src <comando>
```

**Comprobación de import** (obligatoria antes de G1/G2): `env PYTHONPATH=$F1_WT/src $PY -c "import dsdd;print(dsdd.__file__)"` debe imprimir una ruta bajo `$F1_WT/src`; si no, usar un entorno virtual propio en `$F1_SCRATCH` (`uv venv` + `PyYAML==6.0.3`) y registrarlo. No se redefine `HOME`.

**Fixtures de comparación:** se construyen con el generador de F0 (`$VISUAL/fixtures/build_fixture.py`) **a partir del código original** (`BASE_SHA`), no del código modificado, para que el estado del fixture sea el que produce el harness sin `snapshot`; si el generador exige un checkout Git, usar una exportación de `BASE_SHA` en `$F1_SCRATCH/base-src` o la línea base de F0 si sigue disponible; registrar cuál. Las salidas van a `$F1_SCRATCH/fx-<preset>` y nunca bajo los repos.

**Anclas de validación (dos):**
1. **DSDD:** el **SHA de la rama `$F1_BRANCH`**. **En F1 los commits sí son necesarios** (el código de DSDD debe anclarse y `harness.commit` debe ser significativo). Se hacen en la rama dedicada, con autoría del usuario y sin atribución a IA; se pueden hacer varios, pero la validación se hace sobre el **SHA final** con el árbol limpio.
2. **DSDD-Visual:** `docs/fases/F1/evidencia/manifiesto-sha256.txt` (hash de cada entregable de este repo: `fixtures/` nuevo o modificado y `docs/fases/F1/`), como en F0. Sin commits en ese repo.

---

## 6. Contrato normativo de F1 (salida de `snapshot`)

Es la parte que más importa: define lo que F2 completará y F4 consumirá. Los **nombres de claves son los que siguen**; las decisiones de forma interna son libres (§2.3). Si Codex necesita desviarse, lo declara y Claude reconcilia el plan v4 al cierre (§5.2 del plan usa `ok: true/false` por componente; F1 adopta un estado de tres valores porque hay componentes `not-implemented`).

### 6.1 Invocación

`workflow.py [--root DOCS] [--state-dir S] --json snapshot`. Sin opciones propias en F1. **Imprime JSON válido con o sin `--json`.** Reutiliza `workspace.discover` (incluido `--root`). Registrado en `_read_only` y `_dispatch`; **no** crea operación.

### 6.2 Éxito (código de salida 0, aunque sea parcial)

```json
{
  "schema": {"name": "dsdd.snapshot", "version": 0, "experimental": true},
  "generated_at": "<ISO-8601 UTC>", "duration_ms": 0,
  "harness": {"version": "0.1.0", "commit": "<40 hex | null>", "local_changes": false, "dirty_hash": "<hex | null>"},
  "product": {"name": "...", "root": "...", "docs_repo": "docs", "actor": "...", "repos": ["server", "client"]},
  "consistency": {"checked": false},
  "components": {
    "product": {"status": "ok|error", "errors": []},
    "proposals": {"status": "ok|error", "errors": []},
    "tasks": {"status": "ok|error", "errors": []},
    "sprints": {"status": "ok|error", "errors": []},
    "plans": {"status": "not-implemented", "errors": []},
    "findings": {"status": "not-implemented", "errors": []},
    "operations": {"status": "not-implemented", "errors": []},
    "drafts": {"status": "not-implemented", "errors": []}
  },
  "proposals": [
    {"id": "alpha", "status": "ok", "title": "...", "opened": "2026-12-05", "revision": "<sha>",
     "sprints": [{"id": "implicit", "implicit": true, "integrated": 0, "total": 3, "cancelled": 0,
                  "ready_to_test": false, "note": null}]},
    {"id": "beta", "status": "error", "error": {"code": "proposal-unreadable", "...": "..."}}
  ],
  "tasks": [
    {"key": "alpha/T01/server", "proposal": "alpha", "id": "T01", "repo": "server", "title": "...",
     "status": "ok", "state": "pending", "commit": null, "priority": 0, "depends_on": ["T02"], "sprint": "implicit",
     "blockers": null, "blockers_incomplete": true, "action": null, "action_unknown": true, "phases": null}
  ],
  "findings": null, "operations": null, "opening": null
}
```

Reglas normativas:

1. **Desconocido ≠ vacío.** En F1 `blockers`, `action`, `phases`, `findings`, `operations` y `opening` son **`null`** y las tasks llevan `blockers_incomplete: true` y `action_unknown: true`. **Está prohibido emitir `[]` (o `null` con `blockers_incomplete: false`) en campos que F1 no calcula.**
2. **Identidad de task:** `key = <proposal>/<id>/<repo>`; única en toda la salida (la validación rechaza duplicados).
3. **Orden estable:** proposals por `opened` ascendente y luego `id` (no alfabético por `id`: `status` hoy ordena alfabéticamente por ref, `proposals.py:75-79`); si `opened` falta o no es una fecha, la proposal va al final con aviso de componente y desempata por `id`. Tasks: orden de proposals; dentro de cada una, `priority` descendente y orden del documento (como `status`); repos en el orden del manifiesto.
4. **Una task con lectura fallida** se emite con `status: "error"`, `state: null`, `commit: null`, un `error` con scope `task/<proposal>/<id>/<repo>` y **sigue** en la lista (el visor conservará su última etapa). Si **la proposal** no se puede leer, se emite la proposal con `status: "error"`, **sin sus tasks** ni sprints, y un error con scope `proposal/<ref>`.
5. **Sprints:** `integrated` = miembros en `integrated`; `total` = todos los miembros (incluidos cancelados); `cancelled` = miembros cancelados; `ready_to_test` = `true` solo si todos están `integrated` (una cancelada **no** cuenta como integrada, regla de `queries.sprint_progress`); si algún miembro tiene lectura fallida, `integrated` y `ready_to_test` son `null`; `note` = texto breve («1 cancelada: DSDD no la cuenta como integrada») solo si `cancelled > 0`, si no `null`. `task.sprint` es el `id` del grupo (`"implicit"` si no hay sprints explícitos).
6. **Proposals entregadas** (`release/*/release.yaml` con `state: delivered` en la rama de docs) **no aparecen**, igual que en `status`. Si **no se puede leer** algún registro de release, no se sabe cuáles están entregadas: `components.proposals.status = "error"` con scope `release/<nombre>`, y **`proposals`, `tasks` y sprints se emiten `null`** (identidad no fiable; el visor conservará la vista anterior).
7. **`harness`:** `version`/`local_changes` de `version.current()`; `commit` = `git rev-parse HEAD` del checkout de DSDD (`version.checkout()`), `null` si no es un repo; `dirty_hash` = hash (SHA-256 hex) del contenido modificado: cambia al modificar un fichero versionado **y** al añadir un fichero sin seguimiento no ignorado; `null` si no es un repo; con árbol limpio es constante y reproducible.
8. **`consistency`:** exactamente `{"checked": false}`; F3 lo ampliará con campos opcionales (política de evolución: añadir campos opcionales no cambia `schema.version`).
9. **Marcas de tiempo** en ISO-8601 UTC; `duration_ms` entero.

### 6.3 Objeto de error (en `components[*].errors[]` y en `proposal.error`/`task.error`)

`{"code": "<kebab>", "component": "<nombre>", "scope": "product | proposal/<ref> | task/<proposal>/<id>/<repo> | release/<nombre>", "message": "<texto, ≤ 2000 caracteres, truncado con «…[truncado]»>", "retryable": true|false}`. Códigos mínimos de F1: `proposal-unreadable`, `task-state-unreadable`, `release-unreadable`. Un error de fuente **no** hace fallar la instantánea.

### 6.4 Error global (la instantánea no se puede producir)

Misma forma que el resto de comandos: `{"error": "<texto>", "exit_code": 2|3|4}` impreso como JSON. Casos: manifiesto inválido (2), producto no encontrado o varios candidatos (3; mismos textos que `workspace.discover`), docs sin rama de integración (3), y **excepción inesperada = código 4** con `error` que empieza por `internal error:` (y opcionalmente `code: "internal-error"`). **Nunca** se devuelve una instantánea vacía o parcial ante un error de programación. Este manejo vive **dentro de `snapshot`**; no se cambia `main` para otros comandos.

### 6.5 Mapeo propuesto de `retryable`

`Invalid` (formato, YAML/JSON malformado) → `false`; `OSError` y fallos de `git` → `true`; `Blocked` por estado transitorio → `true`; el resto → `false`. La tabla definitiva se documenta en `docs/snapshot.md` y una prueba la ejecuta.

---

## 7. Procedimiento y orden de implementación

**Contrato primero**, después código, después pruebas contra el contrato, después comparación contra `status`. Las ejecuciones de G1 no se paralelizan con nada.

**S0 · Admisión y huellas «antes»**
1. Reconfirmar §4 y registrar diferencias en `evidencia/entorno/antes.txt`.
2. Huellas (mismo método que F0; reutilizar `fixtures/fingerprint.py` si sirve): árbol principal de DSDD (`HEAD`, `status --porcelain=v1 --untracked-files=all -z` hasheado, ramas y worktrees), `DSDD-2` (estado + hash de sus tres ficheros de trabajo), estado real y caché real (lista y hash), recuento de `/tmp/dsdd-suite-resources-<uid>`, versiones (`git`, `uv`, `$PY`, PyYAML, `sw_vers`, CPU).
3. Crear worktree y rama (§5); comprobar `git -C $F1_WT status --short` vacío y `HEAD = BASE_SHA`; comprobación de import; registrar en `evidencia/git/worktree.txt`.

**S1 · Contrato ejecutable**
1. Crear `reference/snapshot-schema.json` (un único fichero) que describe §6 (tipos, obligatorios, `nullable`, enumeraciones, `additionalProperties` permitido en niveles extensibles) y marca la unicidad de `tasks[].key`.
2. Crear `reference/snapshot-examples/{valid,partial,invalid}/*.json`: al menos **2 válidos** (completo con sprints explícitos e implícito; mínimo vacío), **3 parciales** (proposal ilegible; task con error; release ilegible con `proposals: null`) y **≥ 8 inválidos**, cada uno nombrado por su defecto (falta clave obligatoria, tipo erróneo, `tasks[].key` duplicada, versión no soportada, `blockers: []` donde debe ser `null` en F1, `consistency` ausente, estado desconocido en `components`, error sin `scope`).
3. Escribir el validador **en las pruebas** (biblioteca estándar; documentar el subconjunto de JSON Schema que soporta y las reglas extra como la unicidad) y sus pruebas: los ejemplos válidos y parciales **pasan**, cada inválido **falla con el motivo esperado**.

**S2 · Marco de errores y fuentes (módulo nuevo, p. ej. `src/dsdd/snapshot.py`)**
1. Marco: función o clase que ejecuta cada lectura dentro de una **frontera** y devuelve valor o error tipado (`code`, `scope`, `retryable`); captura `DSDDError`, `OSError`, `UnicodeError` y errores de YAML/JSON del harness; **deja pasar** las excepciones de programación para que el borde de `snapshot` las convierta en exit 4 (§6.4).
2. Fuentes en este orden: producto (`workspace.discover` + manifiesto) → listado de proposals congeladas y `delivered` → por proposal: `proposals.frozen(...)` (aislado) → por task: `tasks.task_status(...)` (aislado) → sprints con `proposals.sprint_groups` + conteos.
3. Campos desconocidos y `components` según §6.2; ordenación según §6.2.3; `harness` según §6.2.7.
4. **No** llamar a `tasks.blockers`, `proposals.findings`, `Store.operations` ni leer `plan.yaml`/borradores. Documentar en `docs/snapshot.md` (sección «Lecturas no fijadas») qué funciones reutilizadas leen refs móviles o `repo.head()` por su cuenta (insumo para F3).

**S3 · Integración en la CLI (solo adiciones)**
1. Subparser `snapshot` sin opciones propias; incluirlo en `_read_only` y en `_dispatch`.
2. Salida siempre JSON (con o sin `--json`); el éxito no contiene claves de nivel superior que activen ramas de `_print` (`recommended` junto a `tasks`, `matrix`, `text`) ni `state`/`valid`/`exit_code`.
3. Código de salida: 0 en éxito (incluido parcial); `exit_code` del error global; 4 para excepción inesperada.
4. Demostrar que `git diff $BASE_SHA..HEAD -- src/dsdd/cli.py` contiene **solo líneas añadidas** salvo la línea de `_read_only`.

**S4 · Pruebas G2** (§8) escritas junto al código; ejecutar el módulo nuevo repetidamente durante el desarrollo.

**S5 · Comparación con `status` y fixtures de F0**
1. Construir con el generador de F0 los fixtures: `small`, `barrier`, `delivery`, `custom` (estados variados, dependencias, hallazgo de fase, cerrado, borradores, operaciones) y **`e19`** (una vez; su `status` tarda ≈ 80–90 s).
2. Crear en `$VISUAL/fixtures/` el script de comparación (p. ej. `compare_status_snapshot.py`): ejecuta `status --json` y `snapshot` sobre un fixture, normaliza con `normalize_status.py`, compara **por clave** `state`, `commit`, `priority`, `depends_on` (si `status` no lo trae, contra `propose.yaml`), pertenencia a sprint y `ready_to_test`, y emite un informe JSON por fixture con diferencias, errores de cualquiera de los dos y veredicto.
3. Caracterizar aparte los casos donde `status` falla (p. ej. un `operations/*.json` truncado) y comprobar que `snapshot` no devuelve datos vacíos ni se rompe por ello.

**S6 · Documentación**
`docs/snapshot.md` (contrato completo: invocación, esquema, reglas de §6, tabla `retryable`, política de evolución, límites de F1: **sin coherencia**, **fuentes desconocidas**, lecturas no fijadas) y **una fila + un enlace** en la tabla «Structured command results» de `docs/workflow.md` (**cambio mínimo**: la worktree `DSDD-2` tiene `docs/workflow.md` modificado y habrá conflicto de fusión; registrarlo en el informe para el usuario). No tocar `reference/roles.md`, `skills/` ni `README.md`.

**S7 · Cierre**
1. G1 completa **sola** (una ejecución al menos; repetir si se cambia código tras ella).
2. Commits en `$F1_BRANCH` (varios o uno; sin atribución a IA); árbol limpio.
3. `git diff --stat $BASE_SHA..HEAD` y comprobación contra la **lista permitida** de ficheros (§12).
4. Huellas «después» con el mismo método y comparación.
5. Manifiesto de hashes de los entregables de DSDD-Visual; `hallazgos-para-F2.md`; `informe-implementacion.md` (plantilla en §11.1).

---

## 8. Pruebas

### 8.1 Grupos y comandos

| Grupo | Qué | Comando (desde `$F1_WT`, entorno de §5) | Esperado |
|---|---|---|---|
| **G1** | Suite existente completa | `$PY -m unittest discover -s tests -v` | **158 pruebas previas `OK` sin saltos** + las nuevas de F1; **0 fallos nuevos**; duración registrada |
| **G2** | Pruebas nuevas de `snapshot` | `$PY -m unittest tests.test_snapshot… -v` o `discover -p 'test_snapshot*.py'` | todas `OK` |
| **Comparación** | `status` frente a `snapshot` en fixtures de F0 | script de `$VISUAL/fixtures/` | sin diferencias en los campos comparados; fallos caracterizados |

### 8.2 Contenido mínimo de G2 (ficheros nuevos, p. ej. `tests/test_snapshot_schema.py` y `tests/test_snapshot.py`; las pruebas construyen sus fixtures **dentro** del repo de DSDD con el patrón de `tests/test_workflow.py`, sin importar nada de DSDD-Visual)

1. **Esquema:** ejemplos válidos/parciales pasan; cada inválido falla con su motivo; el validador rechaza duplicados de `key`.
2. **Forma de la salida real** sobre un producto de prueba (2 proposals, tasks `pending` y al menos una `planned`): valida contra el esquema; `blockers`/`action`/`phases` son `null`; `blockers_incomplete` y `action_unknown` son `true`; `components` correctos (`not-implemented` en los cuatro de F2); `consistency == {"checked": false}`.
3. **Equivalencia mínima con `status`** en ese producto: `state`, `commit`, pertenencia a sprint y `ready_to_test`.
4. **Orden:** con `opened` invertido respecto al orden alfabético de `id` (fixture construido o ajustado en el acuerdo antes de congelar), el orden es por `opened` y luego `id`; prioridad descendente dentro de la proposal.
5. **No escritura:** `snapshot` ×20 sobre el producto de prueba no cambia el árbol de ficheros ni el contenido de docs, repos y estado (**incluidos `locks/` y el número de ficheros de `operations/`**) ni crea `__pycache__` en el checkout.
6. **Salidas y códigos:** éxito = 0; manifiesto inválido = 2 con `{error, exit_code}`; varios productos o ninguno = 3; excepción inesperada inyectada (parcheando una función interna) = 4 y `error` que empieza por `internal error:`; salida JSON con y sin `--json`; la salida de éxito no contiene `state`, `valid`, `exit_code` ni la combinación `recommended`+`tasks`.
7. **Inyección de fallos** (cada una verifica scope, código, `retryable`, que las demás unidades salen intactas y que **no se emiten `[]` por error**): `propose.yaml` ilegible en una proposal; `plan.yaml` malformado en el commit de una task (aísla solo esa task: `state: null`, `status: error`); un registro de release ilegible (→ `proposals`/`tasks` `null` y error `release-unreadable`); fallo de `git` simulado (código y `retryable: true`); error de lectura de permisos (`OSError`).
8. **Estado ajeno malformado:** un `operations/*.json` truncado hace fallar `status` (exit 2, caracterización) y **no** afecta a `snapshot`; `components.operations.status == "not-implemented"`.
9. **Sprints:** explícitos con repos mezclados, implícito, con una task cancelada (nota y `ready_to_test: false`), con un miembro ilegible (`ready_to_test: null`).
10. **`harness`:** `commit` = `git rev-parse HEAD`; `dirty_hash` cambia al modificar un fichero versionado y al añadir uno sin seguimiento; es estable con el árbol limpio.
11. **No regresión de la CLI:** `status` y `validate` producen **la misma salida** antes y después en el producto de prueba (comparar con la salida del `BASE_SHA`, p. ej. ejecutándolos en la exportación de la línea base); `status`/`validate` siguen sin crear operaciones.

### 8.3 Comparación con fixtures de F0 (fuera de la suite de DSDD)

Sobre `small`, `barrier`, `delivery`, `custom` (variantes) y `e19`: el informe de comparación debe mostrar **0 diferencias** en `state`, `commit`, `priority`, `depends_on`, sprint y `ready_to_test`, con el mismo conjunto de tasks. Los fallos de `status` se caracterizan aparte (S5.3). **Cobertura no demostrada** (hallazgos ambiguos, combinaciones no generadas, `planning`/interrumpidas sintéticas): se lista, no se afirma.

---

## 9. Criterios de aceptación (objetivos y verificables)

IDs F1-A1…F1-A7 son los del plan v4 (§12.6) afinados; F1-A8…F1-A12 se añaden aquí (y al plan al cierre).

| ID | Criterio | Verificación | Evidencia |
|---|---|---|---|
| **F1-A1** | **G1 completa**: las 158 pruebas previas pasan (`OK`, 0 fallos/errores/saltos nuevos) junto a las nuevas, con comando exacto, código de salida, nº de pruebas y duración; `dsdd` importado desde `$F1_WT/src`; ejecutada **sola**. | El validador ejecuta G1 una vez en un checkout **limpio del SHA final** y compara conjuntos de IDs con la línea base | `g1/run*.txt`, `.exit`, `import-check.txt`, `resumen.json` |
| **F1-A2** | **No escritura:** `snapshot` ×≥ 20 no cambia docs, repos, estado (incluido el **nº de ficheros de `operations/`** y `locks/`) ni el checkout de DSDD salvo artefactos ignorados documentados; sin `__pycache__` nuevo. | Prueba G2 + el validador la repite en un fixture propio | `no-escritura/*.txt`, prueba G2 |
| **F1-A3** | **Esquema:** la salida real valida contra `reference/snapshot-schema.json`; cada ejemplo inválido (≥ 8) es rechazado por el validador con el motivo esperado; los válidos y parciales pasan. | Ejecutar las pruebas de esquema; el validador **añade un inválido propio** y comprueba que falla | `schema/resultados.json` |
| **F1-A4** | **Equivalencia con `status`** en todos los fixtures disponibles de F0 (`small`, `barrier`, `delivery`, `custom`, `e19`): `state`, `commit`, `priority`, `depends_on`, sprint y `ready_to_test` coinciden por clave; donde `status` falla, `snapshot` emite un error de alcance y **no** datos vacíos. Cobertura no demostrada declarada. | Ejecutar el script de comparación (el validador reconstruye al menos `small`, `barrier` y `custom`, y `e19` una vez) | `equivalencia/*.json`, `caracterizacion-fallos.json`, `cobertura.md` |
| **F1-A5** | **Fronteras de error:** proposal ilegible → éxito parcial con error `proposal/<ref>` y el resto intacto; task con `plan.yaml` malformado → solo esa task en error; release ilegible → `proposals`/`tasks` `null` + `release-unreadable`; manifiesto inválido → exit 2 y `{error, exit_code}`; varios productos o ninguno → exit 3; **excepción inesperada → exit 4 con `internal error:`**, nunca una instantánea vacía. | Pruebas G2 + reproducción por el validador de ≥ 3 inyecciones propias | `errores/*.json` |
| **F1-A6** | **Orden:** proposals por `opened` y luego `id` (probado con fechas invertidas respecto al orden alfabético); tasks por prioridad descendente y orden del documento. | Prueba G2 + comprobación en un fixture del validador | `orden/*.json` |
| **F1-A7** | **Harness:** `harness.commit` = `git rev-parse HEAD` del checkout; `dirty_hash` cambia al modificar un fichero versionado y al añadir uno sin seguimiento, y es estable con el árbol limpio; `null`/`null` fuera de un repo Git. | Prueba G2 + repetición manual por el validador | `harness/*.txt` |
| **F1-A8** | **Preservación y aislamiento:** árbol principal de DSDD, `DSDD-2`, ramas y worktrees existentes, estado real y caché real **idénticos** antes/después; el único cambio en el `.git` de DSDD es la rama `$F1_BRANCH` y su worktree; ningún producto real tocado. | Huellas de S0 frente a S7; `git branch -a -vv`; `git worktree list` | `entorno/antes.txt`, `despues.txt`, `comparacion.txt` |
| **F1-A9** | **Cero cambio en comandos existentes:** `git diff --stat $BASE_SHA..SHA` toca **solo** la lista permitida de §12; `cli.py` solo gana líneas (salvo la de `_read_only`); `status` y `validate` dan salidas idénticas a las de `BASE_SHA` en los fixtures; ninguna prueba previa modificada ni saltada. | Revisar el diff completo; comparar salidas | `git/diff-stat.txt`, `git/cli-diff.txt`, `no-regresion/*.json` |
| **F1-A10** | **Contrato de desconocidos:** en toda salida de F1, `blockers`, `action`, `phases`, `findings`, `operations` y `opening` son `null`; las tasks llevan `blockers_incomplete: true` y `action_unknown: true`; los cuatro componentes de F2 son `not-implemented`; ningún `[]` en campos no calculados. | Prueba G2 + escaneo del JSON de cada fixture del validador | `contrato/escaneo.json` |
| **F1-A11** | **Honestidad sobre coherencia:** `consistency == {"checked": false}`; `docs/snapshot.md` declara que F1 **no** garantiza coherencia, enumera las lecturas no fijadas, y ninguna prueba ni documento afirma estabilidad; las lecciones de S6 (lecturas mixtas, JSON truncado) están citadas. | Revisión de la documentación y de las pruebas | `docs/snapshot.md`, `contrato/revision-coherencia.md` |
| **F1-A12** | **Documentación y ancla:** `docs/snapshot.md` completo (invocación, esquema, reglas, `retryable`, evolución, límites); fila y enlace en `docs/workflow.md`; commits sin atribución a IA; el SHA final es el HEAD de `$F1_BRANCH` con árbol limpio; manifiesto de DSDD-Visual verificado antes y después; `hallazgos-para-F2.md` e `informe-implementacion.md` presentes. | `git log`, `git status`, `shasum -a 256 -c` | `git/log.txt`, `manifiesto-sha256.txt` |

**Entorno del usuario (no bloquea el OK técnico de F1):** ninguno propio. Siguen `PENDIENTE-USUARIO`, y **F1 no los da por resueltos**: protocolo manual de S1 (antes de F5), caso real de S4 (producto DSDD real válido), e integrar la rama en el `main` de DSDD.

---

## 10. Estructura de evidencia

```
DSDD-Visual/docs/fases/F1/
├── plan.md                          # este documento
├── informe-implementacion.md        # Codex (una por iteración; las anteriores se conservan con sufijo)
├── informe-validacion.md            # OpenCode
├── hallazgos-para-F2.md             # Codex
└── evidencia/
    ├── manifiesto-sha256.txt        # solo entregables del repo DSDD-Visual
    ├── entorno/{antes,despues,comparacion}.txt
    ├── git/{worktree.txt,log.txt,diff-stat.txt,cli-diff.txt,allowlist.txt}
    ├── g1/{run1.txt,run1.exit,import-check.txt,resumen.json}
    ├── g2/{run.txt,run.exit}
    ├── schema/resultados.json
    ├── equivalencia/{<fixture>.json,caracterizacion-fallos.json,cobertura.md}
    ├── errores/ orden/ harness/ no-escritura/ no-regresion/ contrato/
    └── cierre.md                    # lo escribe el coordinador al emitir OK
DSDD-Visual/fixtures/                # script de comparación (nuevo) y lo que F1 necesite
DSDD  (rama visual-snapshot, worktree F1_WT)
    src/dsdd/snapshot*.py · src/dsdd/cli.py (adiciones) · reference/snapshot-schema.json
    reference/snapshot-examples/** · docs/snapshot.md · docs/workflow.md (fila + enlace)
    tests/test_snapshot*.py
```

Fuera de los repos: `/private/tmp/dsdd-visual-f1/` (fixtures, estados, salidas) y la worktree `~/orca/workspaces/DSDD/visual-snapshot`.

---

## 11. Qué recibe cada agente

### 11.1 Codex (implementación)

**Recibe:** este `plan.md`; el [plan v4](../../plan-dsdd-visual.md) (§5, §11, §12 como contexto); `docs/fases/F0/` (informe de implementación, auditoría de OpenCode, `hallazgos-para-F1.md`, `evidencia/`); `$VISUAL/fixtures/` (generador, normalizador, verificador); las variables de §5; el commit base.
**Debe:** ejecutar S0–S7 en el orden indicado (contrato primero); trabajar **solo** en la worktree `$F1_WT` y en `$VISUAL/fixtures/`+`docs/fases/F1/`; respetar R1–R8; declarar **toda desviación** (incluido cualquier cambio de nombre de clave del contrato); devolver `bloqueado` con preguntas **solo** ante ambigüedad del plan que impida seguir.
**Entrega `informe-implementacion.md`** con: resumen; SHA base y final; lista de ficheros cambiados con motivo; por cada paso S0–S7 los comandos y resultados clave con enlace a evidencia; tabla F1-A1…A12 con «cumple / no cumple / no verificado / pendiente-usuario» y evidencia; desviaciones; cobertura no demostrada; efectos fuera de los repos (rama y worktree creadas, crecimiento de `/tmp/dsdd-suite-resources-<uid>`); aviso del posible conflicto de `docs/workflow.md` con `DSDD-2`; qué conviene que el validador mire con más cuidado.

### 11.2 OpenCode (validación)

**Recibe:** este `plan.md`; el SHA final de `$F1_BRANCH`; la ruta del manifiesto de DSDD-Visual; **no** el razonamiento de Codex. **Lee primero** el plan y el **diff completo** del código y de las pruebas, y **solo después** `informe-implementacion.md`.
**Debe, en este orden:**
1. Juzgar si el plan es verificable (si no, KO «plan defectuoso» → Claude).
2. Verificar manifiestos (`shasum -a 256 -c`) y SHA del HEAD **antes y al terminar**; medir sus propias huellas (principal, `DSDD-2`, ramas, worktrees, estado real, caché, `/tmp/dsdd-suite-resources-<uid>`) antes y después.
3. Trabajar sobre un **checkout limpio y propio del SHA final** (p. ej. `git worktree add --detach` o clon local en `/private/tmp/dsdd-visual-f1-val/`), no sobre la worktree de Codex.
4. Comprobar la **lista permitida** y que `cli.py` solo suma líneas (§12); revisar el diff de la CLI línea a línea.
5. **Reejecutar por su cuenta:** G1 completa una vez, **sola**; G2; no escritura ×20 en fixture propio; esquema (con un inválido propio); equivalencia con `status` reconstruyendo al menos `small`, `barrier` y `custom` (y `e19` una vez); ≥ 3 inyecciones de fallo propias; orden; harness; no regresión de `status`/`validate`; revisión de que ninguna prueba previa fue modificada o saltada.
6. Buscar activamente lo que F1 podría estar **inventando**: `[]` donde debería haber `null`, ausencia de error cuando una lectura falla, etapas por defecto, claves que cambian con el orden, coherencia afirmada.
7. Para cada F1-A* emitir «cumple / no cumple / no verificado / pendiente-usuario» con evidencia; hallazgos `F1-Vk-nn` con severidad y evidencia; veredicto **OK** solo si se cumple la puerta de §12 (plan §12.3 adaptado).
**No debe:** modificar código, plan ni evidencia de Codex; escribir fuera de `informe-validacion.md` y su scratch; dar OK sin reejecutar.

---

## 12. Ancla de validación, lista permitida y puerta de OK

**Lista permitida de ficheros** en `git diff --stat $BASE_SHA..SHA` (DSDD): `src/dsdd/snapshot*.py`, `src/dsdd/cli.py` (solo adiciones, más la línea de `_read_only`), `reference/snapshot-schema.json`, `reference/snapshot-examples/**`, `docs/snapshot.md`, `docs/workflow.md` (una fila y un enlace), `tests/test_snapshot*.py` y, si hace falta, un módulo auxiliar de pruebas con prefijo `snapshot` en `tests/`. **Cualquier otro fichero modificado es hallazgo alto** salvo justificación aceptada por el plan.

**Puerta de OK (adaptación de plan §12.3 a F1):** además de los puntos generales, (a) el SHA validado es el **HEAD actual** de `$F1_BRANCH` con árbol limpio; (b) el manifiesto de DSDD-Visual verificado antes y después coincide; (c) los resultados de G1/G2 que cuentan son los **reejecutados por el validador** sobre el SHA final; (d) los criterios `PENDIENTE-USUARIO` no se cuentan como cumplidos; (e) sin hallazgos críticos o altos abiertos; los medios y bajos pasan al plan de F2 con ID. El coordinador escribe `cierre.md` con el SHA y la evidencia. Si se cambia código después de la validación, **la validación queda anulada** para ese SHA.

---

## 13. Manejo de fallos específico de F1

| Situación | Tratamiento |
|---|---|
| Fallo en G1 que la línea base no tenía | Es regresión: se corrige; no se modifica ni se salta la prueba (R6). Si es una intermitente preexistente, se caracteriza con ≥ 3 repeticiones. |
| `status` y `snapshot` difieren en un campo | Se investiga cuál es correcto con el código de DSDD; si la diferencia es de orden, se compara por clave (§8.3); si es semántica, F1 se corrige. No se «ajusta» el comparador para ocultarla. |
| El generador de F0 no puede producir un caso | Se documenta en `cobertura.md` y se cubre con una prueba G2 sintética dentro de DSDD si es posible; si no, queda como no demostrado. |
| El esquema necesita un campo no previsto | Se declara desviación; Claude reconcilia el plan v4 al cierre. Los cambios compatibles (campo opcional) no cambian `schema.version`. |
| Conflicto potencial de `docs/workflow.md` con `DSDD-2` | Se mantiene el cambio mínimo y se avisa al usuario; no se toca `DSDD-2`. |
| El validador obtiene un resultado distinto | Declarar el margen; una diferencia cualitativa (cumple vs no cumple) es hallazgo alto. |
| KO | Hallazgos `F1-Vk-nn` → Codex; el validador reverifica los fallidos **y** repite G1 completa. **Sin tope fijo de iteraciones**; ante repetición sin progreso o fallo de diseño del contrato, vuelve a Claude. |
| Desacuerdo Codex–OpenCode | Claude arbitra por los criterios de §9; si no los decide, el usuario. |
| Agente cae o agota tiempo | Se relanza el paso con las mismas entradas; el trabajo permanece en la rama. |

---

## 14. Entorno del usuario, límites y qué no se afirma

| Elemento | Estado |
|---|---|
| Protocolo manual de S1 (panel ≥ 50 %, trackpad) | `PENDIENTE-USUARIO`; necesario antes de F5; **no resuelto** |
| Producto DSDD real válido para el caso real de S4 | `PENDIENTE-USUARIO`; **no resuelto** |
| Integración de `visual-snapshot` en `main` de DSDD | Decisión del usuario; fuera de F1 |
| Red | No necesaria en F1 |

**Límites:** salida de F1 **no coherente** ni completa (no hay bloqueos, acciones, fases, operaciones ni borradores); fixtures sintéticos de una máquina; ninguna cifra de rendimiento de F1 es medición de aceptación (la de `snapshot` es F3 y la del ciclo, F6); la equivalencia con `status` se demuestra solo sobre los fixtures generados.

---

## 15. Salida hacia F2

Al cerrar F1, el coordinador entrega a Claude para detallar F2: `cierre.md` de F1, SHA de `$F1_BRANCH`, `hallazgos-para-F2.md`, `docs/snapshot.md`, el esquema y los ejemplos, el script de comparación, y la lista de lecturas no fijadas. F2 **no** se detalla ni inicia hasta que exista el `cierre.md` de F1.

---

## 16. Riesgos de F1

| Riesgo | Mitigación |
|---|---|
| Que `snapshot` copie reglas de `status` en vez de reutilizarlas y diverja | R7 + comparación sobre fixtures + prueba G2 de equivalencia |
| Emitir `[]` o etapas por defecto ante fallos (falsos «sin bloqueos») | Regla normativa §6.2.1, F1-A10 y búsqueda activa del validador |
| Romper `status`/`validate` al tocar `cli.py` | R2, diff de solo adiciones, F1-A9, salida idéntica |
| G1 lenta (8–9 min) frena las iteraciones | G1 al final de cada iteración; G2 y comparación durante el desarrollo |
| `PYTHONPATH` frente al `.pth` editable | Comprobación de import (§5) |
| Conflicto de `docs/workflow.md` con `DSDD-2` | Cambio mínimo y aviso |
| Esquema demasiado rígido para F2/F3 | Campos opcionales permitidos; política de evolución documentada |
| Fixtures de F0 con huecos de cobertura | `cobertura.md` explícito; no afirmar lo no demostrado |
