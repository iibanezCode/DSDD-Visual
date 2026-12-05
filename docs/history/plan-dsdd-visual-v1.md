# Plan de DSDD-Visual

**Estado:** borrador para revisión y auditoría independiente. No se ha implementado nada del producto.
**Fecha:** 4 de diciembre de 2026.
**Autor del borrador:** sesión de planificación (Orca, tarea `task_a7efe9116d07`).
**Harness examinado:** `/Users/igoribanez/Documents/Personal/DSDD`, commit `8b2a58b` (rama `main`), con cambios sin commitear ajenos a este plan (`docs/data-model-consolidation-plan.md` sin seguimiento y un directorio `dsdd/` anidado sin seguimiento). Versión informada por el harness: `0.1.0`, `local_changes: true`.
**Documento previo:** [`dsdd-addon-visual.md`](dsdd-addon-visual.md) (idéntico a `DSDD/docs/addon-visual.md`). Se conserva intacto; este plan lo contrasta en §2 y lo sustituye como referencia operativa.

---

## 1. Resumen

DSDD-Visual será un **monitor local de solo lectura** de un producto DSDD: un tablero con una columna por etapa real de las tasks, agrupado por repositorio y proposal, con avisos separados de bloqueo, dependencias y esperas del usuario, sprints, fases y una zona de proposals en apertura. Se arranca con un comando simple desde la carpeta común que contiene el repo de docs y los repos de código.

Conclusiones del análisis, todas comprobadas en el código del harness y con un fixture aislado (§4):

1. **`workflow.py status --json` es la fuente principal, pero no basta.** No devuelve el título de la task, `depends_on`, `priority`, el título de la proposal, las fases ni la asociación de operaciones con tasks. El título se obtiene de `propose.yaml` en el repo de docs (formato documentado en §4.3 del modelo); las fases, de `plan.yaml` en el commit que `status` ya informa por task.
2. **Los avisos de bloqueo hay que clasificarlos con cuidado.** `blockers[].actor` es siempre la identidad de decisión del producto (`product.actor`), no una persona que "espera"; no sirve para decir quién debe actuar. Dependencias y hallazgos bloqueantes llegan mezclados en `blockers[].message`.
3. **La espera del usuario solo es fiable en un caso:** una operación con `pending` (pregunta de un agente). `waiting-role`, `blocked` e `interrupted` son estados de operación que requieren atención pero no prueban que espere una persona. **La aprobación de integración no deja ningún registro de espera** (`integrate` sin `--approve` es solo lectura). *Corregido tras la auditoría (A-05):* las confirmaciones de `deliver` sí dejan una operación `blocked` visible en `status.operations`, aunque sin tipo explícito (§5.4).
4. **Las proposals en apertura** solo son visibles en el directorio de estado local (`drafts/<clave>/<proposal>.json`), un detalle interno no contractual, y **el borrador no se elimina al congelar**: hay que descartarlo comparando con las proposals congeladas.
5. **`status` es de solo lectura (comprobado) pero lento, y la auditoría midió que escala de forma cuadrática** (A-01): 1,8 s con 3 tasks, 11,4 s con 10, 62 s con 25 y 171 s con 40. **El intervalo de 10 s no está garantizado**; es un valor por defecto condicionado al gate S2 (§12, §18).
6. **Recomendación de interfaz: web local** servida por un proceso nativo Python con pestaña en el navegador integrado de Orca. Es una recomendación, no una decisión cerrada (§7, decisión D1).
7. **Recomendación de instalación: nativa con `uv`**, sin Docker en la primera entrega (§8, decisión D2).

Estimación global: **10–20 jornadas de trabajo asistido**, con confianza baja (§12).

---

## 2. Contraste con el documento previo

El documento previo es una buena propuesta de producto, pero se contrastó con el harness real. Lo desfasado o ausente:

| # | Afirmación o ausencia del documento previo | Realidad en el harness | Fuente | Consecuencia |
|---|---|---|---|---|
| 1 | La consulta `status` se estudiará "como posible fuente principal". | Confirmada como fuente principal, pero incompleta. Cada fila de task trae `proposal`, `task`, `repo`, `state`, `commit`, `blockers`, y `action` si procede. | `queries.py:46-110`; `evidence/status-probe/2-frozen-status.json` | Hace falta complementar (título, dependencias, fases). |
| 2 | Cada tarjeta muestra ID y título. | `status` no incluye título. Está en `propose.yaml`, `tasks[].title`. | `data-model.md` §4.3; `queries.py:70-72` | Lectura adicional de solo lectura con `git show`. |
| 3 | Esperas del usuario "registradas" por DSDD. | El modelo solo tiene estados de operación (`running`, `waiting-role`, `blocked`, `interrupted`, `complete`) y `pending` para preguntas. `blockers[].actor` es siempre `product.actor`. | `cli.py:242-268`; `agents.py:113-125`; `queries.py:70-72`; `data-model.md` §5 | Distinguir tipo de atención (§5.4). No presentar `actor` como "esperando a X". |
| 4 | Las operaciones aprobables aparecen como espera. | `integrate` sin `--approve` es solo lectura: no crea operación, por lo que la **aprobación de integración no es detectable**. En cambio `deliver` sin `--preview` devuelve `blocked` con el blocker "Delivery selection/closure requires explicit confirmation…" y la operación queda `blocked` y visible (corrección A-05; la primera redacción de este plan decía lo contrario). | `cli.py:134-140`, `cli.py:261-267`; `tasks.py:1007-1014`; `deliver.py:991-992,1009-1011`; sonda `6-ops.json` | Aprobación de integración: limitación explícita (§13). Confirmación de delivery: se muestra como operación `blocked` de `deliver`, identificada por el texto del blocker (§5.4). |
| 5 | "Fuente fiable de apertura pendiente de comprobación". | Los borradores viven en `<state>/drafts/<clave>/<proposal>.json` y no se borran al congelar. `status` no los muestra. | `proposals.py:438`, `proposals.py:474`; sonda `2-state-files.json` | Fuente interna no contractual, con adaptador y descarte por proposals congeladas (§5.5). |
| 6 | Sin mención de sprints. | `status` devuelve `sprints` por proposal con `implicit`, miembros por task/repo y `ready_to_test`. Un sprint puede abarcar repos. Un miembro cancelado no cuenta como integrado. | `queries.py:21-43`; `data-model.md` §4.3; `proposals.py:148-160` | Se incorporan etiqueta de sprint y resumen por proposal. |
| 7 | Sin mención de cómo se localiza el producto. | `workspace.discover` solo descubre desde dentro de un repo Git o por un registro en el estado. Desde una carpeta común sin Git no encuentra nada salvo con `--root`. Con varios productos, el harness bloquea. | `workspace.py:151-195` | El visor implementa su propia detección y pasa siempre `--root` (§9). |
| 8 | Las tasks integradas permanecen hasta el deliver y luego desaparecen. | Cierto y automático: `status` omite por defecto proposals con `release/*/release.yaml` en estado `delivered` en la rama de docs. Integradas y canceladas siguen siendo filas hasta entonces. | `proposals.py:82-90`; `queries.py:50-54` | Sin lógica propia. |
| 9 | Resultado de verificaciones como dato opcional. | El estado de intentos de suite no se expone en `status`; los intentos locales viven en `plan.yaml` (`local_attempts`) y la entrega en `release/`. | `queries.py:112-160`; `data-model.md` §4.18 | Fuera de V1, coherente con la decisión del usuario. |
| 10 | Estados `planning` y `draft` en una columna. | `planning` = existe la rama de la task sin registro de plan; `draft` = estado del registro de plan. Ambos válidos. | `tasks.py:43-55`, `tasks.py:672` | Se mantiene la columna agrupada. |
| 11 | Agente y sesión como capacidades futuras. | El harness no registra qué agente ejecuta qué. | `agents.py` (solo petición/resultado) | Sin fuente en DSDD; solo asociación externa (§14, F5). |
| 12 | El harness puede estar en cualquier versión. | `status` informa `harness.recorded/executed/version_changed`. El checkout actual está sucio (`local_changes: true`). | `version.py`; `queries.py:98-105` | El visor no puede tratar `local_changes` ni `version_changed` como error. |

Elementos del documento previo que **se confirman** sin cambios: identidad de task por proposal+repo+ID (§2 del modelo), columnas acordadas, solo lectura, 10 s por defecto, DSDD como fuente de verdad, tasks visibles solo con proposal congelada.

---

## 3. Fuentes y viabilidad por requisito

Clasificación de fuentes:

- **C — Contractual:** documentada como interfaz (`workflow.md`, "Structured command results") o formato de artefacto del modelo de datos.
- **D — Documentada pero no como interfaz:** formato de artefacto descrito en el modelo (ruta y campos), leído con `git show`.
- **I — Interna:** detalle de implementación que el código produce hoy sin documentarlo como contrato.

| Requisito del usuario | Fuente | Clase | Fiabilidad | Viabilidad V1 |
|---|---|---|---|---|
| Todas las tasks activas, integradas y canceladas hasta deliver | `status.tasks[]` | C | Alta | Sí |
| Identidad proposal + ID + repo | `status.tasks[].proposal/task/repo` | C | Alta | Sí |
| Etapa (columna) | `status.tasks[].state` | C | Alta | Sí; estado desconocido va a columna "Otros" con aviso |
| Título de la task | `propose/<ref>/propose.yaml` → `tasks[].title`, leído con `git show <docs integration>:…` | D | Alta | Sí |
| Título de la proposal | `propose.yaml` → `title` | D | Alta | Sí |
| Motivos completos del bloqueo | `status.tasks[].blockers[].message` | C | Alta | Sí, sin recortar |
| Bloqueo registrado (hallazgo bloqueante) | `blockers[]` + `status.findings[]` (`blocks`, `affected`, `phase`) | C | Media: la clasificación se hace por coincidencia exacta (§5.3) | Sí |
| Dependencias | `propose.yaml` → `depends_on` + estado de la task dependida en el mismo `status` | D | Alta | Sí |
| Espera de usuario por pregunta pendiente | `status.operations[].pending` | C | Alta | Sí (zona general) |
| Asociación operación ↔ task | `args` del registro de operación en `<state>/operations/<id>.json` | I | Media: acreditable solo si el comando es `plan`/`implement`/`finding`/`integrate` y la terna existe en `status` | Sí, con acreditación estricta; si no, zona general |
| Operaciones que requieren atención | `status.operations[]` (`state` ≠ `complete`) | C | Alta | Sí |
| Proposals en apertura | `<state>/drafts/<clave>/<ref>.json` menos congeladas y entregadas | I | Media (§5.5) | Sí, con adaptador y verificación de clave en CI; si la lectura no es fiable se oculta la zona y se avisa |
| Sprints (etiqueta y resumen) | `status.sprints[]` | C | Alta | Sí |
| Listo para probar | `status.sprints[].ready_to_test` | C | Alta | Sí |
| Grupo implícito identificado | `status.sprints[].implicit`, `id: "implicit"` | C | Alta | Sí |
| Fases (mínimo detalle) | `plan.yaml` en `status.tasks[].commit`: `phases[].id` y `completed_phases` | D | Media: `commit` es null en `pending` | Sí: "n de m completadas" |
| Fase actual | primera de `phases` no incluida en `completed_phases`, solo con `state == implementing` y plan legible | D | Media-baja | Solo si se cumplen las condiciones; si no, no se muestra |
| Resultados de pruebas de deliver | — | — | — | Excluido por decisión del usuario |
| Nombre de agente / actividad de sesión | Ninguna en DSDD; posible vía `orca agent list` + ruta de la worktree de la task | Externa | Baja | Fuera de la primera entrega |
| Producto y repos | `product.yaml` en la rama de integración de docs (`repos[].name/path/integration`) | C | Alta | Sí (orden de lanes, detección) |
| Versión del harness | `status.harness` | C | Alta | Sí (informativa) |

**Consecuencia:** la primera entrega es viable con las fuentes C y D completas. Las fuentes I (borradores y asociación de operaciones) quedan aisladas tras adaptadores con un contrato de prueba que detecta cambios del harness, y degradan a "zona general" u ocultan la zona con aviso explícito.

---

## 4. Evidencia obtenida con fixture aislado

Se construyó un producto de prueba con el propio harness (repos Git temporales, `--state-dir` temporal, sin tocar `~/.local/state/dsdd`). Script y salidas en [`evidence/status-probe/`](evidence/status-probe/) (`probe.py` se ejecuta con el `.venv` de DSDD; reutiliza `tests/test_workflow.py`). Contenido relevante:

| Hallazgo | Evidencia |
|---|---|
| `status` es de solo lectura: tras ejecutarlo como proceso separado, ni `.git` de docs, server y client ni el estado cambiaron (tamaños y mtimes, excluyendo `locks/`). | `3b-timing.json` (`unchanged: true`) |
| Latencia con 3 tasks: **2,13 s** (intérprete del venv, sin `uv run`). La complejidad apunta a O(tasks × refs): `blockers` llama a `task_status` y `findings` por task. Escala real **sin medir**. | `3b-timing.json`; `queries.py:67-72`; `tasks.py:58-71`; `proposals.py:357-374` |
| Proposal solo con borrador: `status` devuelve `tasks: []`, `operations: []`. El borrador existe en `drafts/<clave>/first.json`. | `1-draft-status.json`, `1-draft-listing.json` |
| Tras congelar, el borrador sigue en `drafts/`. | `2-state-files.json` |
| Filas de task: `{proposal, task, repo, state, commit, blockers[{message, actor}], action?}`; sin título. | `2-frozen-status.json` |
| La dependencia aparece como `blockers: [{message: "T01 must be implemented in server", actor: "Release owner"}]`. El `actor` es `product.actor`. | `2-frozen-status.json` |
| Sprint implícito: `{id: "implicit", implicit: true, tasks[], ready_to_test: false, commits: {}}`. | `2-frozen-status.json` |
| `plan.yaml` en el commit de la task: `phases[]`, `completed_phases`, `state`, `task_definition.title`. | `3d-plan-yaml.json` |
| Pregunta de agente: la operación queda `blocked` con `pending {id, question, evidence, recommendation, role}` y `blocker` con el texto. `status.operations[]` la incluye sin `args` ni task. | `4-question-result.json`, `4-question-status.json` |
| El registro completo (`<state>/operations/<id>.json`) trae `args` con `--root … --state-dir … --json implement first T01 server`: de ahí sale la asociación. | `4-operation-records.json` |
| `integrate` sin `--approve` devuelve `approval-required` y **no crea registro**; `status.operations` no cambia y `actions` solo ofrece `integrate/first/T01/server` como siguiente acción. | `6-integrate-approval.json`, `6-status-after-approval-request.json`, `6-ops.json` |
| Las operaciones completadas (`setup`, `propose`, `plan`) no aparecen en `status.operations`. | `4-operation-records.json` vs `4-question-status.json` |

**Lo que no se ha comprobado** (se resuelve en la fase 0): latencia a escala; qué estados deja `deliver` con confirmaciones pendientes; el comportamiento de `status` durante una operación mutadora concurrente; ejecución con `uv run --script` (arranque en frío); detección del checkout de DSDD desde un producto.

---

## 5. Arquitectura propuesta

Capas independientes, con el núcleo sin dependencia de interfaz:

```
carpeta común (docs + repos)          estado local de DSDD (solo lectura)
        │                                         │
 ┌──────▼─────────────── dsdd_visual ─────────────▼──────────────────────┐
 │ discovery   → producto único (docs root) o error explicativo          │
 │ harness     → ejecuta `workflow.py --root DOCS --json status`          │
 │ adapters    → proposals (git show), plans (git show), operations,     │
 │               drafts (lectura del estado, aislados y verificados)      │
 │ model       → Snapshot normalizado + diagnósticos + procedencia        │
 │ refresh     → ciclo periódico, sin solapamiento, última vista buena    │
 │ service     → HTTP local GET-only (127.0.0.1): /api/snapshot, estáticos│
 └──────────────────────────────┬────────────────────────────────────────┘
                                │
                  Vista web (HTML+CSS+JS sin build)
```

### 5.1 Instantánea (contrato interno visor ↔ vista)

La vista solo consume una instantánea JSON versionada (`schema: 1`). Esbozo:

```json
{
  "schema": 1,
  "product": {"name": "...", "docs_root": "...", "repos": ["server", "client"]},
  "cycle": {"started_at": "...", "finished_at": "...", "duration_ms": 2130,
            "state": "ok|partial|failed", "last_success_at": "...", "interval_s": 10},
  "harness": {"executed": "0.1.0", "recorded": "0.1.0", "local_changes": true, "contract": "known|unknown"},
  "warnings": [{"code": "...", "message": "...", "scope": "...", "source": "..."}],
  "opening": {"available": true, "proposals": [{"ref": "...", "title": "...", "updated_at": "..."}]},
  "attention": [{"operation": "...", "command": "...", "state": "...", "kind": "question|role|blocked|interrupted",
                 "text": "...", "task": null}],
  "proposals": [{"ref": "...", "title": "...",
                 "sprints": [{"id": "...", "implicit": true, "integrated": 1, "total": 3, "ready_to_test": false}]}],
  "tasks": [{"key": "proposal/T01/server", "proposal": "...", "id": "T01", "repo": "server", "title": "...",
             "state": "implementing", "column": "implementing",
             "sprint": {"id": "implicit", "implicit": true},
             "phases": {"done": 1, "total": 3, "current": null},
             "blockers": {"dependencies": [...], "findings": [...], "unclassified": [...]},
             "attention": [{"operation": "...", "kind": "question", "text": "..."}],
             "provenance": {"state": "status", "title": "propose.yaml@sha", "phases": "plan.yaml@sha"}}]
}
```

Cada campo derivado de una fuente D/I lleva su procedencia y puede faltar (`null` + advertencia); nunca se rellena por inferencia.

### 5.2 Columnas y orden

Columnas fijas (configurables en una lista corta de agrupación, ver §9): `pending` · `planning`+`draft` · `planned` · `implementing` · `implemented` · `integrated` · `cancelled`. Un `state` desconocido va a una columna "Otros" visible con advertencia (no se descarta). Una task con operación bloqueada **no cambia de columna** (coherente con el documento previo).

**Orden estable:** lanes por orden de `repos` en `product.yaml` (fallback alfabético); proposals por `opened` y luego ID; tasks dentro de la celda en el orden de `status` (prioridad descendente, luego orden del documento). Nada se reordena por estado, hora o actividad, de modo que una tarjeta solo se mueve al cambiar de columna.

### 5.3 Clasificación de avisos de task (separados y sin inventar)

Tres marcas distintas por tarjeta, con texto completo disponible:

| Marca | Cómo se determina |
|---|---|
| **Dependencia** | `blockers[].message` es exactamente `"<X> must be implemented in <repo>"` y `<X>` está en `depends_on` de la task. Se muestra la task dependida y su estado actual (tomado de la misma instantánea). |
| **Bloqueo registrado** | `blockers[].message` empieza por `"<ID>: "` con `<ID>` en `status.findings[]` y `blocks` verdadero. Se muestra ID y resumen. |
| **Espera de usuario** | Solo la operación asociada con acreditación y `pending` no nulo (pregunta de agente). |

Un `blockers[]` que no encaja en ninguna de las dos primeras se muestra como **"bloqueo sin clasificar"** con su texto íntegro (nunca como dependencia o hallazgo supuestos). `blockers[].actor` **no se muestra** como quien espera. Un cambio de formato del mensaje degrada a "sin clasificar", no a información falsa; un test de contrato lo detecta.

La acción `action` de `status` (por ejemplo `integrate …` para tasks `implemented`) puede mostrarse como texto discreto "siguiente acción disponible"; **no** se resalta ni se rotula como espera, porque DSDD no registra esa espera (§3, §13). Es una decisión menor pendiente (O3).

### 5.4 Operaciones que requieren atención

Zona general "Requiere atención" con todas las operaciones de `status.operations[]` (ya excluyen `complete`), con su tipo:

| `state` | `pending` | Tipo mostrado |
|---|---|---|
| `blocked` | sí | Pregunta pendiente (decisión del usuario) |
| `waiting-role` | — | Rol pendiente (revisión/redacción por una sesión de agente; no es necesariamente el usuario) |
| `blocked` | no | Operación bloqueada (texto completo de `blocker`). Si el comando es `deliver` y el texto es el blocker de confirmación de selección o de cierre, se rotula "Confirmación de entrega pendiente" (identificación por texto; degradar a "operación bloqueada" si no coincide) |
| `interrupted` | — | Operación interrumpida |
| `running` | — | En ejecución (informativo; puede ser obsoleta si el proceso murió; no se afirma lo contrario) |

Una operación se **asocia a una task solo si se acredita**: registro leído de `<state>/operations/<id>.json`, `product` coincide con la raíz, el subcomando es `plan`, `implement`, `finding` o `integrate`, los tres argumentos posicionales siguientes forman una terna `(proposal, task, repo)` que existe en `status.tasks[]`. Cualquier otro caso permanece en la zona general. Una operación asociada aparece en la tarjeta **y** sigue visible en la zona general (no se oculta para evitar pérdida si la asociación fuese errónea).

### 5.5 Proposals en apertura

Fuente: `<state>/drafts/<clave>/<ref>.json`, con `<clave>` = primeros 24 caracteres hexadecimales del SHA-256 de la serialización JSON de la ruta resuelta del producto (`workspace.Product.key`, `storage.digest`). Se muestran los borradores cuya `ref` **no** está congelada en la rama de docs ni entregada. Se muestra título (`agreement.title`) y fecha de último cambio (mtime). Reglas de honestidad:

- Si el directorio de estado no existe o no se puede leer, se oculta la zona y se emite una advertencia explícita ("no se puede determinar el estado de apertura"), en lugar de mostrar "ninguna".
- Un borrador abandonado aparece indefinidamente; la edad visible evita ocultarlo.
- La verificación de que la clave calculada coincide con la del harness es un **test de contrato** que ejecuta el harness real sobre un fixture.
- Se asume `--state-dir`/`DSDD_STATE_DIR` configurables; por defecto `~/.local/state/dsdd`.

### 5.6 Sprints

Etiqueta del sprint en cada tarjeta a partir de `status.sprints[]` (clave `(task, repo)`). Resumen por proposal: por sprint, `integradas/total` y marca "listo para probar" cuando `ready_to_test` es verdadero. El grupo implícito se identifica como tal (`implicit: true`) y se etiqueta "Sprint único (implícito)". Un sprint puede contener tasks de varios repos y se muestra con todas ellas. Una task cancelada cuenta en `total` y se anota aparte ("1 cancelada"), de acuerdo con la regla del harness de que no se trata como integrada. El resumen es por proposal, no por lane, para no repetirlo por cada repo.

### 5.7 Fases

`plan.yaml` se lee en `status.tasks[].commit` con `git show` en el repo de la task: `phases[].id` y `completed_phases` → "fases n/m". **Fase actual** solo si `state == implementing`, el plan es legible y existe al menos una fase no completada; si no, no se muestra. `commit == null` (task `pending`) significa sin plan. Un plan ilegible genera advertencia parcial, no error global.

### 5.8 Lectura parcial

Cada ciclo ejecuta: (1) `status` (obligatorio); (2) lecturas D/I (`propose.yaml`, `plan.yaml`, operaciones, borradores). Si (1) falla, el ciclo falla y se conserva la última instantánea buena. Si (1) tiene éxito y alguna lectura de (2) falla, el ciclo es **parcial**: se publican los datos disponibles, los campos afectados quedan `null` y hay una advertencia visible con el motivo. El resultado de un ciclo es `ok`, `partial` o `failed`.

---

## 6. Configuración y detección del producto

### 6.1 Arranque

```sh
cd <carpeta-común>          # contiene el repo de docs y los repos de código
dsdd-visual                 # o: uv run --project <ruta a DSDD-Visual> dsdd-visual
```

Opciones mínimas: `--root RUTA` (producto explícito), `--dsdd RUTA` (checkout de DSDD), `--state-dir RUTA`, `--interval SEGUNDOS`, `--host`/`--port`. Equivalentes por variable (`DSDD_ROOT`, `DSDD_STATE_DIR`, `DSDD_VISUAL_INTERVAL`) y fichero opcional de usuario `~/.config/dsdd-visual/config.toml` (TOML, biblioteca estándar). **El visor nunca escribe en los repos del producto ni en el estado de DSDD.**

### 6.2 Detección del producto

1. Si hay `--root`: se usa; si no tiene `product.yaml` válido, error explicativo.
2. Si no: candidatos = directorio actual si contiene `product.yaml` + `*/product.yaml` un nivel por debajo. (El layout actual de Batura es `Projects/<Cliente>/repos/<repo>`, con la carpeta común `repos/` y `product.yaml` en el repo de docs; el nivel de búsqueda es una hipótesis a verificar en la fase 0 contra productos reales.)
3. Un candidato válido → producto identificado. Cero candidatos o varios → **error explicativo** que lista lo buscado y lo encontrado, e indica `--root`. No se elige uno "por defecto".
4. Se localiza el harness: `--dsdd`, luego `DSDD_ROOT`, luego (hipótesis, a verificar) la resolución de `.claude/skills/dsdd-status` o `.agents/skills/dsdd-status` del producto hacia el checkout. Si no se encuentra, error explicativo. El visor ejecuta `uv run --script <dsdd>/scripts/workflow.py --root <docs> [--state-dir S] --json status`.

Detalle importante: `product.yaml` se lee **en la rama de integración de docs** (como hace el harness), no en el árbol de trabajo. Un `product.yaml` modificado sin commitear no se refleja; el visor lo indica si detecta diferencia.

### 6.3 Columnas

Configuración por defecto interna con las siete columnas acordadas. El fichero de usuario puede renombrar, reordenar y reagrupar estados. No se reproduce lógica de DSDD en la configuración.

---

## 7. Interfaz: terminal frente a web (decisión D1 pendiente)

Contexto de uso: pestaña o panel de Orca junto a agentes, 50 % o más de la pantalla; desplazamiento con trackpad en ambos ejes; adaptación al ancho.

| Criterio | A. Web local (proceso nativo + pestaña en el navegador integrado de Orca) | B. Terminal (TUI) en una pestaña de Orca | C. HTML estático autorefrescado (`file://`) |
|---|---|---|---|
| Desplazamiento en ambos ejes con trackpad | Nativo del navegador; barras y cabeceras `sticky` | **Incierto:** depende del soporte de rueda horizontal del emulador de terminal; hay que verificarlo (S3). Probable limitación | Nativo, pero la recarga resetea el scroll |
| Adaptación al ancho | CSS responsive, cuadrícula con anchos mínimos por columna | Reflujo manual de texto; ancho mínimo útil mayor | Como A |
| Tablero con tarjetas, color, destacado de avisos | Natural | Posible con texto/colores, más limitado y laborioso | Como A |
| Texto completo de motivos | Expandible sin límite | Se corta por ancho de celda | Como A |
| Dependencias de código | Servidor stdlib + HTML/JS sin build; ninguna dependencia nueva de frontend | Biblioteca TUI (p. ej. Textual) o curses; dependencia nueva | Ninguna, pero necesita proceso de refresco |
| Coste de ejecución | Proceso local + puerto en `127.0.0.1` | Proceso local, sin puerto | Proceso local + escritura de un fichero |
| Integración con Orca | Pestaña del navegador integrado, ligada a la worktree (documentado en la guía `orca-cli`); persistencia entre reinicios sin verificar (S1) | Pestaña de terminal estándar | Pestaña del navegador con `file://` |
| Fuera de Orca | Cualquier navegador | Cualquier terminal | Cualquier navegador |
| Riesgos | Puerto ocupado; seguridad local (§11); la pestaña necesita abrirse a mano o con `orca` | Scroll horizontal; mucha densidad de información en poco ancho; pruebas de UI más difíciles | Recarga con parpadeo; sin API de estado; mal para "actualización visible" y avisos |
| Pruebas automatizadas de UI | DOM/HTTP/capturas posibles | Más difíciles | Como A |

**Recomendación: A (web local)**, porque el requisito de scroll bidimensional con trackpad, tarjetas con texto completo y adaptación al ancho encaja con el navegador y se aleja de la parte menos verificable del terminal. Coste reconocido: un puerto local, abrir la pestaña (una vez por sesión de Orca) y mantener un servidor. El usuario aceptó un proceso local, pero **no aprobó definitivamente la web**; esta decisión queda pendiente de confirmación (D1) y se puede cerrar con el spike S1 (¿se abre y persiste la pestaña en Orca?) y, solo si se duda de A, S3 (scroll horizontal en terminal).

Como el núcleo (lector + instantánea + refresco) es independiente de la interfaz, una TUI futura reutiliza todo salvo la capa de presentación. C se descarta.

**Maquetación objetivo (V1):** columnas fijas con ancho mínimo (≈ 150–170 px) y desplazamiento horizontal cuando no caben; cabecera de columnas `sticky` arriba y etiqueta de lane `sticky` a la izquierda; vista compacta por debajo de ≈ 700 px de ancho de panel; barra de estado fija (última lectura, edad, indicador de actualización, avisos); zonas de "proposals en apertura" y "requiere atención" encima del tablero, plegables. Valores exactos por validar con capturas en el panel real de Orca.

---

## 8. Instalación: nativa o Docker (decisión D2 pendiente)

Accesos locales necesarios: leer el repo de docs y todos los repos de código (por `git`), leer el checkout de DSDD y su `workflow.py`, y leer el estado `~/.local/state/dsdd` (preguntas, borradores). `product.yaml` declara rutas relativas (`../server`) y el estado guarda rutas absolutas del producto.

| Criterio | Nativa (`uv`) | Docker |
|---|---|---|
| Simplicidad | `uv` ya instalado en esta máquina; un comando | Imagen con Python, `uv`, git y el harness; montajes; puerto |
| Rutas | Idénticas a las del harness | Hay que montar la carpeta común **en la misma ruta absoluta** para que las rutas del manifiesto y del estado coincidan |
| Permisos de Git | Mismo usuario | Usuario distinto puede activar `safe.directory` / "dubious ownership" |
| Rendimiento | Local | Montajes de ficheros en macOS suelen ser más lentos; `status` ejecuta muchos subprocesos `git` y ya tarda segundos |
| Aislamiento y portabilidad | Depende de Python ≥ 3.11, `uv` y `git` | Alta, a costa de lo anterior |
| Estado del harness | Mismo `~/.local/state/dsdd` | Montaje de solo lectura (`:ro`) |
| Dependencias de arranque | Python/uv | Docker Desktop en ejecución |

**Recomendación: nativa con `uv`** (`uv tool install --editable <ruta>` para obtener el comando `dsdd-visual` en cualquier carpeta, o `uv run --project`). El visor usa la biblioteca estándar más PyYAML en la misma versión que fija DSDD (`PyYAML==6.0.3`). Docker se difiere a una fase posterior solo si hay que distribuirlo a otras personas; su Dockerfile no entra en V1. Decisión pendiente del usuario (D2), con coste de revertirla bajo porque el núcleo no depende de cómo se empaquete.

Detalle de empaquetado: repo `DSDD-Visual` con `pyproject.toml` (Python ≥ 3.11), paquete `src/dsdd_visual/`, `tests/`, `fixtures/`, y `AGENTS.md`/`CLAUDE.md` propio. Cuando se cree el código, hay que añadir la carpeta a la guía de `~/Documents/CLAUDE.md` §6 (Personal), previa confirmación del usuario según su regla "si dudas, pregunta"; este plan no modifica ese fichero.

---

## 9. Tratamiento de errores y refresco

### 9.1 Máquina de estados

```
arranque ──► detección ──ok──► producto identificado ──► ciclo ──► ok | parcial | fallido
                │                         │                         │
         error explicativo          reintento cada intervalo   conserva última vista buena
        (sale con código ≠ 0,       (sin solapamiento)         y avisa; no vacía el tablero
         informe para agente)
```

- **Antes de identificar el producto** (detección o localización del harness): el visor imprime el informe y termina con código distinto de cero; no hay tablero que conservar. No reintenta.
- **Después de identificarlo:** cualquier fallo (por ejemplo `status` con código 2/3/4, JSON inválido, tiempo agotado, proceso no encontrado, repo temporalmente ilegible) se reintenta en cada ciclo. Con el servidor ya en marcha, un fallo en el **primer** ciclo muestra la página con el informe de error y sigue reintentando.
- **Un solo ciclo en vuelo.** El siguiente empieza `interval` segundos después del **inicio** del anterior; si el ciclo dura más que el intervalo, el siguiente arranca al terminar y la barra de estado indica "ciclo lento (N s)". Tiempo máximo por ciclo configurable (por defecto, un múltiplo del intervalo, por afinar tras S2).
- **Lectura durante escritura de DSDD:** `status` no toma locks, por lo que un ciclo puede coincidir con una operación mutadora y fallar o dar datos inconsistentes (por ejemplo la excepción por hallazgos ambiguos). Mitigación: un reintento inmediato antes de dar el ciclo por fallido; datos de un ciclo `ok` nunca se mezclan con otro.

### 9.2 Visibilidad

Barra de estado permanente: hora de la última lectura **correcta** y su edad (se actualiza en el cliente cada segundo), indicador "actualizando…" mientras haya un ciclo en vuelo, estado `ok/parcial/fallido`, versión del harness (informativa), y número de avisos. Con datos de más de 3 intervalos o un ciclo fallido, la vista se marca como **desactualizada** (borde/banda visible), conservando la última instantánea. Las lecturas parciales listan qué datos faltan y por qué.

### 9.3 Informe de error inicial (útil para un agente)

Texto en Markdown, copiable, impreso en la terminal y mostrado en la página cuando el servidor está activo:

- qué se intentó (directorio actual, `--root`, variables, ruta del harness),
- candidatos encontrados (rutas) y motivo de descarte,
- comando exacto ejecutado, código de salida, `stdout` y `stderr` truncados con indicación del recorte,
- versión del visor, versión y `local_changes` del harness, Python y `uv`,
- causas probables y siguiente paso sugerido (p. ej. "varios productos: usar `--root`"),
- aviso de que el visor es de solo lectura y no corrige nada.

### 9.4 Compatibilidad con el contrato

Al leer `status`, el visor valida las claves esperadas del contrato (`product`, `tasks`, `sprints`, `operations`, `findings`, `harness`). Una clave ausente produce error de contrato con el informe anterior; una clave desconocida se ignora. La versión del harness solo informa; se mantiene una lista de versiones/commits contra los que pasan los tests de contrato.

---

## 10. Pruebas con fixtures aislados

Principios: ninguna prueba toca el estado real (`~/.local/state/dsdd`), los productos reales ni la red. Cada escenario se genera en directorios temporales con `--root` y `--state-dir` explícitos, usando el **harness real** como constructor (patrón de `tests/test_workflow.py` y `fixtures/delivery-concurrency/build.py`), con commit del harness anotado.

### 10.1 Escenarios

| ID | Escenario | Comprueba |
|---|---|---|
| E0 | Producto vacío | tablero vacío sin error |
| E1 | Solo borrador | proposal en apertura; sin tasks |
| E2 | Congelada, todo `pending` | columnas, títulos, identidad |
| E3 | Mezcla: `planning`, `planned`, `implementing`, `implemented`, `integrated`, `cancelled` | cada estado en su columna |
| E4 | Misma ID en dos repos y en dos proposals | identidad `proposal/id/repo` |
| E5 | Dependencia no cumplida | marca de dependencia, no de bloqueo |
| E6 | Hallazgo bloqueante | marca de bloqueo con ID y resumen |
| E7 | Bloqueo no clasificable (mensaje sintético) | "sin clasificar" |
| E8 | Sprints explícitos entre repos y sprint implícito | etiqueta, integradas/total, listo para probar, cancelada |
| E9 | Pregunta pendiente asociada | marca de espera y zona general |
| E10 | `waiting-role`, `interrupted`, `blocked` sin pregunta | tipos y zona general; sin asociación a task |
| E11 | Operación no asociable (`deliver`, argumentos no acreditables) | solo zona general |
| E12 | Proposal entregada (registro `release.yaml` mínimo sintético, marcado así) | desaparece del tablero |
| E13 | Dos `product.yaml` candidatos | error explicativo |
| E14 | Sin `product.yaml` | error explicativo |
| E15 | Manifiesto roto / `status` con código 2/3/4 | fallo tras identificar, reintento, última vista conservada |
| E16 | `propose.yaml` ilegible o `plan.yaml` ilegible | ciclo parcial con advertencia |
| E17 | Hallazgos ambiguos (`Blocked`) | informe de error del harness |
| E18 | Estado desconocido sintético en el JSON | columna "Otros" con aviso |
| E19 | Producto con N tasks sintéticas (p. ej. 10, 40, 100) | latencia y límite de ciclo (S2) |
| E20 | Fase: `implementing` con `completed_phases` parciales; `pending` sin plan | "n/m" y fase actual solo si procede |

### 10.2 Tipos de prueba

1. **Contrato con el harness real:** se ejecuta `workflow.py status` y se comprueba el esquema esperado, la clave de borradores, la forma de `args` y de `blockers`. Falla de forma localizada si el harness cambia. Requiere el checkout de DSDD (variable `DSDD_ROOT`); se salta con motivo explícito si falta.
2. **Unitarias del modelo:** clasificación, columnas, orden estable, sprints, asociación acreditada, parcialidad. Con JSON capturado (golden) además de harness real.
3. **No escritura:** antes y después de cada lectura se compara el contenido de docs, repos y estado (como `probe.py`), excluyendo `locks/`.
4. **Servicio:** ciclo sin solapamiento, intervalo configurable, conservación de la última vista, reintentos tras fallo, límites de tiempo, vinculación a `127.0.0.1`, solo `GET`, rechazo de `Host` no local.
5. **Vista:** pruebas de DOM y capturas a anchos 600/900/1400 px, desplazamiento horizontal y vertical, cabeceras `sticky`, banda de desactualizado; dependencia de desarrollo opcional (Playwright). Verificación manual con la pestaña de Orca como criterio de aceptación.
6. **Humo de arranque:** ejecución del comando desde una carpeta común temporal con un producto, sin `--root`.

---

## 11. Seguridad y privacidad

Solo escucha en `127.0.0.1`, solo `GET`, sin CORS, validación de `Host`/`Origin` (contra DNS rebinding). Sin autenticación porque no hay acciones ni escritura; los textos de bloqueos, hallazgos y preguntas pueden contener información sensible del cliente, por lo que no se expone fuera del bucle local. No se escribe en repos ni estado. No se invoca ningún modelo de IA.

---

## 12. Fases, estimaciones y dependencias

Las estimaciones son **jornadas de trabajo asistido por agente más revisión humana**, rangos amplios y **confianza baja**: no hay código, la latencia a escala es desconocida y el empaquetado en Orca no está probado.

| Fase | Contenido | Depende de | Estimación | Salida / criterio de cierre |
|---|---|---|---|---|
| **F0 · Spikes** | S1 pestaña del navegador de Orca (abrir URL local, persistencia, ancho útil); S2 latencia de `status` con 10/40/100 tasks y 5+ hallazgos; S3 (condicional) scroll horizontal en terminal de Orca; S4 detección del checkout de DSDD y búsqueda de `product.yaml` en productos reales de `Projects/*/repos`; S5 estados que deja `deliver` con confirmaciones pendientes; S6 `status` durante una mutación concurrente; arranque en frío con `uv run --script` | — | 1–2 | Notas con resultados en `docs/`; cierre de D1 y D2; intervalo/límite de ciclo recomendados |
| **F1 · Núcleo lector** | Detección, ejecución de `status`, adaptadores D/I, modelo e instantánea, clasificación, constructor de fixtures y tests de contrato/no escritura (E0–E8, E12–E14, E18, E20) | F0 (S2, S4) | 3–6 | Instantánea correcta sobre fixtures; contrato y no escritura en verde |
| **F2 · Servicio y refresco** | Ciclo sin solapamiento, estados, errores, informe para agentes, configuración, CLI, HTTP local; E9–E11, E15–E17, E19 | F1 | 2–4 | Escenarios de error y refresco en verde; informe revisado por un agente |
| **F3 · Vista web** | Tablero, tarjetas, zonas, resumen, sprints, barra de estado, scroll bidimensional, ancho, desactualizado | F1 (esquema), F2 para integración | 3–6 | Capturas 600/900/1400 px; verificación en panel de Orca |
| **F4 · Aceptación** | Pruebas de extremo a extremo, revisión de documentación, instalación limpia, prueba con un producto real en solo lectura, auditoría | F1–F3 | 1–2 | Criterios de §14 cumplidos o limitaciones registradas |
| **F5 · Posterior (sin compromiso)** | Agente y sesión (Orca), TUI, Docker, solicitudes al harness | F4 | n/a | Fuera de la primera entrega |

Total F0–F4: **10–20 jornadas**. Factores que más lo mueven: latencia de `status` (si exige caché o lectura por git directa, +3–5), integración con Orca (+1–3), fidelidad de adaptadores I.

Se acepta entrega parcial: si una fuente D/I resulta poco fiable (por ejemplo la asociación de operaciones), esa capacidad se publica degradada o se pospone con la limitación escrita en §13, sin bloquear el resto.

### 12.1 Dependencias

| Dependencia | Uso | Riesgo |
|---|---|---|
| Checkout de DSDD (`scripts/workflow.py`) | fuente `status` | Cambios de contrato; checkout sucio |
| Python ≥ 3.11, `uv`, `git` | ejecución | Disponibles hoy (`uv` en `/opt/homebrew/bin/uv`, Python 3.15.2) |
| PyYAML `6.0.3` | lectura de `propose.yaml` y `plan.yaml` | Mantener la versión del harness |
| Biblioteca estándar (`http.server`, `tomllib`, `subprocess`, `json`) | servicio y configuración | — |
| Navegador (Orca integrado u otro) | vista | Persistencia de pestaña (S1) |
| Playwright (solo desarrollo, opcional) | pruebas de vista | Peso; sustituible por verificación manual |
| Orca (`orca` CLI) | abrir pestaña, F5 | Opcional |

Sin Node, sin build de frontend, sin base de datos y sin red.

### 12.2 Solicitudes opcionales al harness (no bloquean; no se modifica DSDD)

Cada una eliminaría un adaptador: título, `depends_on`, `priority` y fase en las filas de `status`; asociación de operaciones a task en `status.operations`; un campo explícito de "espera de usuario"; listado contractual de borradores; registro de espera de aprobación de integración y de delivery.

---

## 13. Limitaciones explícitas de la primera entrega

1. **No se detecta la espera de aprobación de integración**: DSDD no la registra. Las confirmaciones de delivery se muestran como operación `blocked` identificada por el texto del blocker. Los hallazgos con `phase` y los de tasks integradas o canceladas no llegan a `blockers[]`; se muestran desde `status.findings` en una zona global (§18, A-04). Los reinicios por revisión de proposal no tienen superficie en V1 salvo, si D3 lo permite, lectura de `restarts/` (A-06).
2. `waiting-role` se muestra como rol pendiente, no como espera del usuario.
3. Las proposals en apertura dependen de un detalle interno del estado local; si no se puede leer, la zona se oculta con aviso.
4. La fase actual solo aparece en `implementing` con plan legible.
5. Sin nombre de agente ni actividad de sesión.
6. Sin resultados de pruebas de deliver ni de intentos de suite.
7. Sin filtros, historial, acciones ni multiproducto.
8. `product.yaml` se interpreta como lo hace el harness (rama de integración); cambios sin commitear no se reflejan.
9. La latencia mínima de actualización la fija la duración de `status`, no solo el intervalo.
10. Un `status` ejecutado durante una mutación de DSDD puede fallar o mostrar un estado transitorio; se reintenta.

---

## 14. Criterios de aceptación

Verificables sobre fixtures salvo indicación. Cada uno traza un requisito acordado.

**Arranque y detección**
- A1. Desde una carpeta común con exactamente un `product.yaml` candidato, un solo comando levanta el visor sin argumentos.
- A2. Con cero o varios candidatos, termina con código distinto de cero y un informe que lista lo buscado, lo encontrado y cómo corregirlo. No elige uno.
- A3. Un fallo del harness o del manifiesto tras identificar el producto no termina el servicio: se reintenta cada intervalo y se muestra el informe.
- A4. El informe inicial contiene los elementos de §9.3 y es suficiente para que un agente sin contexto previo localice la causa (se verifica dándoselo a una sesión nueva en la auditoría).

**Solo lectura**
- A5. Tras todos los escenarios, docs, repos y estado de DSDD son idénticos antes y después (excepto `locks/`). No hay endpoints distintos de `GET`.

**Tablero**
- A6. Siete columnas fijas con los estados acordados; estado desconocido → "Otros" con aviso.
- A7. Agrupación por repo y proposal; la misma ID en repos o proposals distintos produce tarjetas distintas (`proposal/id/repo`).
- A8. Se incluyen todas las tasks activas, integradas y canceladas de proposals no entregadas, y desaparecen al entregarse la proposal.
- A9. Cada tarjeta muestra ID, título, etapa y motivos completos de sus avisos.
- A10. Dependencia, bloqueo registrado y espera de usuario son marcas visualmente distintas; un bloqueo no clasificable se muestra como tal. Nunca se muestra `actor` como persona que espera.
- A11. El orden es estable entre ciclos sin cambios de datos y entre reinicios.

**Zonas**
- A12. Proposals en apertura aparecen solo con borrador no congelado ni entregado; si no se puede determinar, la zona se oculta con advertencia.
- A13. Las operaciones que requieren atención aparecen en la zona general; una se asocia a task solo con acreditación (E9–E11).
- A14. Sprints: etiqueta en la tarea; resumen por proposal con integradas/total y "listo para probar"; el grupo implícito se identifica; los sprints entre repos se representan.
- A15. Fases: "n/m" con plan legible; fase actual solo en `implementing` con plan legible.

**Refresco y errores**
- A16. Intervalo por defecto configurable (10 s si el gate S2 lo sostiene en el tamaño objetivo; si no, el valor medido más margen); nunca dos ciclos solapados; para el tamaño de producto objetivo el ciclo completo termina dentro del intervalo o la vista declara la frescura real (duración del ciclo visible).
- A17. Se muestran la última lectura correcta, su edad en vivo y un indicador de actualización en curso.
- A18. Ante fallo, la última vista se conserva, se marca desactualizada y se avisa; ante lectura parcial, se listan los datos ausentes y el motivo.

**Interfaz**
- A19. A 600, 900 y 1400 px de ancho el tablero es utilizable; con trackpad se desplaza horizontal y verticalmente; cabeceras de columna y lane permanecen visibles al desplazar.
- A20. Se abre y funciona en una pestaña del navegador integrado de Orca con ≥ 50 % de pantalla y fuera de Orca en un navegador común (verificación manual con captura).

**Instalación y contrato**
- A21. Instalación limpia documentada y probada con `uv`.
- A22. Los tests de contrato pasan contra el commit de DSDD indicado y fallan de forma localizada si cambia el formato de `status`, de los borradores o de `args`.
- A23. No se usa ningún modelo de IA ni red en el funcionamiento normal.

**Entrega parcial**
- A24. Toda capacidad no entregada figura en §13 con su motivo.

---

## 15. Riesgos

| # | Riesgo | Prob. | Impacto | Mitigación |
|---|---|---|---|---|
| R1 | `status` tarda demasiado a escala y hace inviable 10 s | Media | Alto | S2 temprano; ciclo sin solapamiento; mostrar duración; plan B: lecturas git propias con la misma semántica (coste +3–5 jornadas) |
| R2 | Adaptadores internos (borradores, `args`) rompen con una versión del harness | Media | Medio | Tests de contrato; degradación a zona general; solicitudes al harness (§12.2) |
| R3 | Clasificación de mensajes de bloqueo falla por cambio de texto | Media | Bajo | Coincidencia exacta; "sin clasificar" como salida segura |
| R4 | La pestaña del navegador de Orca no persiste o no cabe | Media | Medio | S1; abrir con `orca` desde un comando; alternativa TUI |
| R5 | Falsa sensación de "no espera nadie" por esperas no registradas | Alta | Medio | Limitación explícita visible en la interfaz (texto fijo en la zona de atención) |
| R6 | Lectura concurrente con mutaciones | Media | Bajo | Reintento; no mezclar ciclos; estado "parcial" |
| R7 | `product.yaml` del árbol de trabajo distinto del de la rama | Baja | Bajo | Aviso explícito |
| R8 | Información sensible expuesta en el bucle local | Baja | Medio | `127.0.0.1`, validación de `Host`, solo `GET` |
| R9 | Producto con muchas proposals/tasks vuelve ilegible el tablero | Media | Medio | Fuera de V1 filtros/historial; plegado de zonas; prueba E19 de legibilidad |
| R10 | DSDD sigue cambiando (plan de consolidación pendiente) | Alta | Medio | Anotar commit; contrato versionado; tests de contrato frecuentes |

---

## 16. Decisiones pendientes y cuestiones abiertas

**Decisiones del usuario**

- **D1. Interfaz:** web local (recomendada) frente a terminal. Se puede cerrar tras S1.
- **D2. Instalación:** nativa con `uv` (recomendada) frente a Docker.
- **D3. Alcance de lectura de fuentes internas:** aceptar el uso de borradores y registros de operaciones del estado local de DSDD (clase I) en V1, con degradación explícita, o dejar apertura y asociación para cuando el harness las exponga.

**Cuestiones menores**

- O1. Contar las tasks canceladas en `total` del sprint (propuesto: sí, anotadas aparte).
- O2. Orden de agrupación configurable repo→proposal frente a proposal→repo (propuesto: solo repo→proposal en V1).
- O3. Mostrar la `action` recomendada de `status` como texto neutro en la tarjeta.
- O4. Nivel de búsqueda de `product.yaml` (propuesto: actual + un nivel) y ubicación del checkout de DSDD.
- O5. Contador global de tareas esperando al usuario (el documento previo lo dejó abierto; no incluido).
- O6. Actualizar `~/Documents/CLAUDE.md` §6 y crear `CLAUDE.md`/`AGENTS.md` del repo cuando exista código.

---

## 17. Apéndice: fuentes consultadas

| Fuente | Uso |
|---|---|
| `DSDD/AGENTS.md`, `README.md`, `pyproject.toml` | Alcance, requisitos (Python ≥ 3.11, `PyYAML==6.0.3`) |
| `DSDD/reference/data-model.md` §2, §4.1, §4.3, §4.7, §4.13, §4.19, §5 | Identidad, manifiesto, proposal, sprints, plan, hallazgos, estados |
| `DSDD/docs/workflow.md` ("Structured command results") | Contrato JSON de `status` |
| `DSDD/docs/hooks.md`, `reference/roles.md` | Roles de agente, `waiting-role`, preguntas |
| `DSDD/skills/dsdd-status/SKILL.md` | Invocación de `status` |
| `src/dsdd/queries.py` | `status`, `sprint_progress`, forma de filas y operaciones |
| `src/dsdd/tasks.py` | `task_status`, `blockers`, estados y `completed_phases` |
| `src/dsdd/proposals.py` | `frozen`, `all_frozen`, `delivered`, `sprint_groups`, `findings`, borradores |
| `src/dsdd/storage.py` | `Store`, operaciones, `digest`, directorio de estado |
| `src/dsdd/workspace.py` | Manifiesto, `discover`, `Product.key` |
| `src/dsdd/cli.py` | Operaciones, `_read_only`, estados de salida |
| `src/dsdd/agents.py` | `pending`, `waiting-role` |
| `src/dsdd/version.py` | Versión informativa |
| Guía `orca-cli` (`orca skills get orca-cli`) | Navegador integrado, lanzamiento de agentes |
| `evidence/status-probe/` | Sonda con fixture aislado (§4) |

Para reproducir la sonda: `PROBE_OUT=<dir vacío> DSDD/.venv/bin/python evidence/status-probe/probe.py`. Las rutas absolutas dentro de las salidas son de directorios temporales ya eliminados.

---

## 18. Resultado de la auditoría independiente y su integración

Auditoría realizada por una sesión de OpenCode (informe completo: [`auditoria-opencode.md`](auditoria-opencode.md)): 19 hallazgos (1 crítico, 6 altos, 8 medios, 3 bajos, 1 informativo), veredicto **apto con condiciones**. Se contrastaron en el código los tres principales (A-01, A-04, A-05) y se confirmaron; el resto se acepta salvo lo indicado. **Los cambios ya aplicados arriba son solo los que corrigen afirmaciones erróneas (A-01 en el resumen, A-05 en §2/§5.4/§13, A-04 en §13, A-02 en A16).** El resto queda como **trabajo pendiente de incorporar al plan**, listado aquí para que no se pierda; el plan no se da por cerrado hasta resolverlo.

| ID | Sev. | Disposición | Qué falta o se decide |
|---|---|---|---|
| A-01 | crítico | **Aceptado, confirmado.** `status` llama a `findings` por task y `findings` recorre todas las tasks → O(tasks²). Mediciones del auditor: 3→1,8 s, 10→11,4 s, 25→62 s, 40→171 s. | S2 pasa a gate previo a F1. Intervalo por defecto derivado de la medición. Contingencia de lector propio (+3–5 jornadas más mantenimiento y tests de equivalencia) dentro del total, no solo en R1. Posible solicitud al harness (§12.2). |
| A-02 | alto | Aceptado. A16 ya condicionado. | E19 debe medir ciclo completo, con varias proposals, y el tamaño objetivo debe fijarse (cuestión nueva O7). |
| A-03 | alto | Aceptado. Reclasificar como I/D los campos no documentados en `workflow.md:134` (forma de `tasks[]`, `sprints`, `ready_to_test`, `operations[].pending/blocker`). `harness.executed` no identifica commit. | Corregir la columna "Clase" de §3; registrar commit/hash del harness en la instantánea; golden schema contra commit fijado. |
| A-04 | alto | **Aceptado, confirmado** (`tasks.py:69`: hallazgos con `phase` se omiten; `queries.py:79`: no se calculan blockers en integradas/canceladas). | Añadir `findings` a §5.1; zona global "Hallazgos" con insignia en tarjetas afectadas; escenario E6b. |
| A-05 | alto | **Aceptado, confirmado; corregía un error de este plan.** | Aplicado en §2, §5.4, §13. Falta el escenario E21 y el criterio de aceptación. |
| A-06 | alto | Aceptado. Reinicios, revisiones y `addresses` sin superficie. | Decidir con D3 si se lee `restarts/`; en cualquier caso insignia "revisión/reinicio" cuando una task retroceda; E22; limitación ya anotada en §13. Reconsiderar la promesa de §5.2 de que la tarjeta "solo se mueve al cambiar de columna" (retrocesos posibles). |
| A-07 | alto | Aceptado (comprobado por el auditor: `uv run --script` crea `__pycache__` en el checkout del harness, ignorado por Git). | Lanzar con `PYTHONDONTWRITEBYTECODE=1`; incluir el checkout del harness en A5 o documentar la excepción. |
| A-08 | medio | Aceptado. §6.2 detecta `product.yaml` en el árbol, pero `workspace.discover` lee antes de la rama y usa el registro `products.json`; con estado nuevo falla, con producto registrado funciona desde la carpeta común. | Revisar §2 fila 7 (redacción demasiado absoluta) y decidir entre reutilizar la lógica del registro o la detección propia con prueba de ambos casos. |
| A-09 | medio | Aceptado: `planning` tiene `commit` sin `plan.yaml`; `cancelled` también tiene `commit` null. | Decidir lectura de plan por `state`, no por `commit == null`; corregir §5.7 y §3. |
| A-10 | medio | Aceptado. | Añadir a §11: render con `textContent`, CSP, `nosniff`, prueba con `<script>` en títulos y mensajes. |
| A-11 | medio | Aceptado. | Documentar arranque en frío y `uv run --offline` tras warm-up; reconsiderar A23 ("sin red") para instalación frente a régimen normal. |
| A-12 | medio | Aceptado: `status.operations` no trae `updated`; una pregunta abandonada parecería espera actual. | Leer `updated` del registro, mostrar edad y marcar "posiblemente obsoleta". |
| A-13 | medio | Aceptado: un `plan.yaml` malformado hace fallar `status` entero (código 2) y §9.1 lo reintenta sin pausa. | Distinguir errores transitorios de permanentes con backoff; E15 para ambos. |
| A-14 | medio | Aceptado. | Matriz requisito → fuente → prueba → criterio; criterios para A-04/05/06/07/10/12; A4 y A20 con procedimiento verificable. |
| A-15 | medio | Aceptado. | Separar S2 como primer entregable y reestimar tras S2/S4; el rango de §12 se considera provisional hasta entonces. |
| A-16 | bajo | Aceptado (`TASK = T\d{2}`, `proposals.py:18`). | E19: IDs T00–T99 y varias proposals. |
| A-17 | bajo | Aceptado. | Añadir `opened` y `priority` a §3. |
| A-18 | bajo | Aceptado. | Definir `subcommand` + `args` en §5.1; `pending_role` solo desde el registro. |
| A-19 | info | Aceptado. | Aclarar redacción multiproducto y que `status.product` es un nombre. |

### 18.1 Discrepancias y límites que se señalan, no se ocultan

1. El plan original afirmaba que las confirmaciones de delivery no dejaban registro (§1.3 de la primera redacción, §2 fila 4, §13.1). Era **falso**; está corregido, y queda sin verificar en vivo (S5) cómo se ve en `status` el estado exacto de una entrega a medias.
2. El auditor midió latencias muy superiores a la sonda propia (2,1 s con 3 tasks) porque la sonda original no escaló; la medición cuadrática es suya y se acepta porque coincide con la lectura del código. No se ha repetido con un producto real ni se ha probado el tamaño objetivo.
3. El auditor no probó la pestaña de Orca, Docker, un producto real, ni concurrencia con una mutación (S1, S4, S6 siguen pendientes).
4. Algunas recomendaciones del auditor (p. ej. leer `restarts/`, pedir cambios al harness) amplían el alcance o tocan el contrato de DSDD; quedan como decisiones del usuario (D3) y no se asumen.
5. El auditor modificó únicamente `auditoria-opencode.md`; no se verificó con herramientas que no tocó otros ficheros.
6. Pendientes de la lista anterior: el cuerpo del plan (§3, §5.1, §5.7, §6.2, §10.1, §11, §14) aún no incorpora las filas marcadas "Aceptado" sin aplicar; una revisión posterior debe integrarlas o descartarlas con justificación.
7. Cuestión nueva **O7**: tamaño objetivo del producto (nº de tasks y proposals) para fijar el intervalo y A16.
