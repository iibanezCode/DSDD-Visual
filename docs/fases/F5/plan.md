# F5 · Visor: vista web — plan detallado (v1)

**Fase:** F5 del [plan v4](../../plan-dsdd-visual.md) (§6, §7.2, §8, §10, §11 G3/E2E/Orca, §12.6 F5, §12.8). **Fecha del detalle:** 5 de diciembre de 2026.
**Estado:** detallado; **sin implementar**. Lo redacta Claude y lo implementa Codex. Por decisión explícita del usuario el proceso es **detalle con Claude e implementación con Codex, sin auditoría ni validación intermedia** (sin OpenCode, sin precomprobación obligatoria, sin puerta de OK del §12.3). Este documento **no declara ningún OK ni valida nada**: las comprobaciones de §5–§6 las ejecuta Codex como autoverificación y su informe lo dirá así.
**Repo de código:** DSDD-Visual (`/Users/igoribanez/Documents/Personal/DSDD-Visual`, rama `main`, **sin commits**; todo está sin seguimiento). **DSDD no se modifica en esta fase.**
**Base heredada:** F4 implementada **sin auditoría** ([`informe-implementacion.md`](../F4/informe-implementacion.md), [`hallazgos-para-F5.md`](../F4/hallazgos-para-F5.md), [`docs/api.md`](../../api.md)). F2 y F3 (productor) tampoco están auditadas. Pin del contrato: DSDD **`d598d18aa522a1152371d7b8d2ac8b72c1ed3383`** (`compat/dsdd.json`: `cierre: null`, `auditado: false`).
**Estimación:** 3–6 jornadas (confianza baja).

---

## 1. Propósito y alcance

Sustituir la página mínima de F4 (`static/index.html` de 2 líneas y `static/status.js` de 12) por el **tablero web** del §6/§8 del plan v4, consumiendo **solo** `GET /api/snapshot` y `GET /api/refresh`:

1. **Tablero:** columnas fijas por etapa, lanes repo → proposal, tarjetas con avisos separados, texto breve y completo desplegable, cabeceras y etiquetas de lane `sticky`, desplazamiento horizontal y vertical, vista compacta.
2. **Zonas plegables:** proposals en apertura, requiere atención, hallazgos globales y resumen de sprints.
3. **Resumen global y barra de estado** (última lectura completa con edad viva, ciclo en curso, `ok/parcial/fallido`, avisos, causa del último fallo, «Actualizar ahora»).
4. **Estados desconocidos y datos conservados** siempre visibles como tales, nunca como vacío ni cero (§5 de este plan).
5. **Plazo externo y fallos de ciclo**: la vista los explica sin perder los datos anteriores (§4.6).
6. **Accesibilidad** verificable (§4.7) y **seguridad de salida** (`textContent`, CSP, `nosniff`).
7. **Verificación**: lógica combinatoria en una capa pura (node), DOM/geometría/accesibilidad en el navegador de Orca por CLI, y **una** prueba extremo a extremo con DSDD real.

**Fuera de alcance (no se hace):** filtros, historial, acciones desde el visor, sobrescritura de columnas, asociación agente↔task, umbral o marca de obsolescencia por edad (U16), marca de «aprobación de integración» (U4), causa estructurada de `deliver` (U14), cambios en DSDD, cambios en el contrato, auditoría, medición de aceptación del ciclo (F6), persistencia de la pestaña de Orca.

---

## 2. Decisiones y restricciones

### 2.1 Decisiones de este detalle (no se reabren sin motivo técnico)

| # | Decisión | Motivo |
|---|---|---|
| D1 | **Navegador de pruebas: CLI de Orca; Playwright descartado.** `orca tab create/viewport/eval/snapshot/screenshot/console/tab close` (Orca 1.4.290 en esta máquina; S1 de F0 ya los usó). Sin dependencias nuevas ni descargas de binarios. Playwright (no instalado, `playwright` ausente) exigiría red y autorización (§12.8); solo se retoma si la CLI no puede hacer algo imprescindible, y entonces se declara `NO VERIFICADO` y se pregunta, no se instala. | §11 G3, §12.10: «se decide en el detalle de F5». Cero dependencias de ejecución se mantiene (F4-D7). |
| D2 | **Tres capas de verificación, cada caso en una sola.** (a) **Modelo puro** `static/model.js` probado con `node` (sin npm; `/opt/homebrew/bin/node` existe): agrupación, avisos, contadores, edades, truncado, saneado, códigos de error. (b) **Python `unittest`**: servidor, rutas estáticas, búsqueda de APIs prohibidas, contraste de tokens, estructura HTML, cobertura de `docs/api.md`. (c) **Navegador (Orca)**: DOM real, texto hostil, geometría/`sticky`, accesibilidad, consola, reflujo vivo. | §11: «los casos combinatorios se prueban en su capa y no se repiten en el navegador» (F5-A8). |
| D3 | **`node` es dependencia de desarrollo de G3 desde F5** (no de ejecución). Si falta, el wrapper Python **falla con un mensaje claro**; no salta. Se documenta en `README.md`/`CLAUDE.md`. | F4 prohíbe saltos silenciosos. |
| D4 | **El grupo de navegador NO está en `unittest discover`.** Es `scripts/browser_check.py`. Si Orca no está accesible termina con **código 3 y `NO VERIFICADO: <motivo>`**, nunca como «pasa» ni como salto. | Hace falta el runtime gráfico de Orca; no debe romper la suite hermética. |
| D5 | **Sin framework ni build.** Tres ficheros JS clásicos (`model.js`, `render.js`, `status.js`) con `defer`, un `app.css`, `favicon.svg`. Sin módulos ES, sin `eval`/`new Function`, sin recursos externos. | §8; CSP `default-src 'self'` se mantiene **sin relajar**. |
| D6 | **El tablero es un `<table>` real** (`#board` contenedor con `overflow:auto`; `thead th` y `tbody th` `sticky`). Es la misma estructura que midió S1 de F0 ([`fixtures/s1/board.html`](../../../fixtures/s1/board.html), `measure.py`): `#board`, `thead th:nth-child(2)`, `tbody th`. | Semántica de tabla para lectores de pantalla y geometría ya validada en Orca. |
| D7 | **Rutas estáticas por lista cerrada** en `server.py` (§4.2); sin cadenas de consulta (`?x` sigue siendo 404), sin `HEAD`. Añadir `/static/favicon.svg` y enlazarlo, para que el navegador **no pida `/favicon.ico`** (un 404 contaría como error de consola en F5-A7). `data:` queda prohibido por CSP, así que no se usa icono en línea. | F4-A5 intacto; consola limpia. |
| D8 | **La vista no deduce nada que el contrato no dé** (`phases.ready`, «fase actual», clasificación de bloqueos, aprobación de integración, inactividad, obsolescencia). Lo desconocido se rotula «desconocido» con su causa. | U6, U7, U12, U14, U16; `docs/api.md`. |
| D9 | **Edad = dato, nunca interpretación.** Operaciones: `age_s_at_read + (ahora − read_at)` (`api.md`). Mismo estilo a 5 s que a 5 h; ningún umbral, atenuación, agrupación ni orden por edad. Formato fijo: `hace 45 s`, `hace 6 min`, `hace 3 h 12 min`, `hace 2 d 4 h`. Una operación `running` antigua lleva en su detalle «la antigüedad no prueba que el proceso siga vivo ni que haya terminado». | U7, U16, §6.4, E23. |
| D10 | **`blockers[].kind` fuera de `dependency`/`finding` → «Sin clasificar».** El contrato real solo admite esos dos valores (`schema.json`: enum) y `contract.validate` **no** los valida en ejecución, de modo que un valor nuevo llegaría a la vista. El plan v4 llamaba `unclassified` a la rama por defecto; el productor actual no la emite. La rama existe y se prueba en la capa de modelo con un caso sintético; en E2E no aparece y no se finge. | Discrepancia plan v4 ↔ contrato real (como D2 de F4). |
| D11 | **No se modifica la API de Python salvo `server.py` (lista estática).** No se tocan `cycle.py`, `merge.py`, `contract.py`, `runner.py`, `report.py`, `config.py`, `cli.py` ni `contract/`/`compat/`. Si un defecto de F4 bloquea la vista, se declara como **desviación** con su cambio mínimo y su prueba en el informe. | F4 sin auditar: se hereda, no se reescribe. |
| D12 | **Sin commits ni `git add` en DSDD-Visual** (como F4-D8): no hay commits y `docs/`, `fixtures/`, `contract/`… son del usuario y están sin versionar. Se identifica la entrega con manifiesto SHA-256. | Preservar cambios existentes. |

### 2.2 Restricciones (R)

| ID | Restricción |
|---|---|
| R1 | **Modificar solo:** `src/dsdd_visual/static/{index.html,status.js}` (existen) y nuevos `app.css`, `model.js`, `render.js`, `favicon.svg`; `src/dsdd_visual/server.py` (solo la lista estática); `docs/api.md` (rutas y comportamiento de la página); `README.md`, `CLAUDE.md`, `AGENTS.md` (una línea de comandos de prueba y el requisito de `node`); nuevos `tests/**`, `scripts/browser_check.py` y `docs/fases/F5/**` (salvo este `plan.md`). Cualquier otro fichero existente: **hash idéntico antes y después**. |
| R2 | **Cambios sin seguimiento ajenos y worktrees ajenas intactos.** `~/Documents/Personal/DSDD` (`main`, `8b2a58b`, con cambios sin commitear del usuario), `~/orca/workspaces/DSDD/DSDD-2` (`simplify-audit`) y `~/orca/workspaces/DSDD/visual-snapshot` (`d598d18`, limpia) **no se escriben**: se registra HEAD y `git status` antes/después. Para el E2E se **clona localmente** el pin a `/private/tmp/dsdd-visual-f5/dsdd-pin` (`git clone --local --no-hardlinks <worktree> …` y `git checkout d598d18…`); funciona aunque la worktree se haya movido porque el commit sigue en el repositorio. |
| R3 | Todo efecto fuera del repo vive en `/private/tmp/dsdd-visual-f5/` (clon del pin, fixture, caché de `uv` copiada, config). Ni `~/.local/state/dsdd`, ni la caché de hooks, ni un producto real se tocan. |
| R4 | **Solo lectura del producto, loopback, `textContent`.** Prohibido en `static/`: `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `DOMParser`, `createRange().createContextualFragment`, `eval`, `new Function`, `setTimeout/setInterval` con cadena, `javascript:`, atributos `on*=`, `style=` en HTML o `setAttribute('style', …)`, `<script>`/`<style>` en línea, URLs `http(s)://` y `//` externas, `fetch` a otro origen. El estilo dinámico solo por clases o por CSSOM (`el.style.setProperty`), que CSP permite. |
| R5 | **Navegador de Orca: solo pestañas creadas por el script.** Se registra el `--page` devuelto por `orca tab create --json`, se opera con `--page <id>` y se cierra con `orca tab close --page <id>` en un `finally`; no se listan ni se tocan pestañas del usuario. Un servidor de prueba por ejecución, en `127.0.0.1` con puerto efímero, detenido al terminar. |
| R6 | **Sin atribución a la IA** en código, documentos, mensajes ni evidencia (búsqueda de control en F5-A11). |
| R7 | **Si el plan es ambiguo o contradictorio, Codex devuelve `bloqueado` con la pregunta** en lugar de decidir. |

### 2.3 Qué decide Codex sin consultar

Nombres internos de funciones y clases CSS; tamaños, colores y espaciados concretos **siempre que** cumplan §4.4–§4.7 y los umbrales medibles de §6; orden de implementación dentro de un paso; textos secundarios no listados en §4.5 (en español, breves); estructura interna de los casos de prueba; qué ayudas de CLI añadir a `browser_check.py`.

---

## 3. Contrato real que consume la vista (lo que importa a F5)

La forma real manda sobre el esbozo del plan v4 (`contract/schema.json`, `contract/examples/valid/f2-derived.json`, `merge.py`, `docs/api.md`). La vista recibe el sobre `{generation, published_at, status, view, report}`.

| Dato | Forma real | Uso en la vista |
|---|---|---|
| `view.product` | `{name, root, docs_repo, actor, repos[]}` | Título; **orden de lanes = `repos[]`** (orden del manifiesto). Un `repo` de task que no esté en `repos[]` va al final, alfabético, con aviso. |
| `view.proposals[]` | `{id, status, title, opened, revision, sprints[], findings_status, stale, read_at, error?}` | Sub-lanes en el orden recibido (no se reordena); resumen de sprints. |
| `proposals[].sprints[]` | `{id, implicit, integrated\|null, total, cancelled, ready_to_test\|null, note\|null}` | «Sprint único (implícito)» si `implicit`; `integrated`/`ready_to_test` `null` = desconocido; `note` es de DSDD (`1 cancelada: DSDD no la cuenta como integrada`) y se muestra tal cual. |
| `view.tasks[]` | `{key, proposal, id, repo, title, status, state\|null, commit, priority, depends_on, sprint, blockers\|null, blockers_incomplete, blockers_known, action\|null, action_unknown, action_known, phases\|null, phases_known, plan_status, phase_findings\|null, operations\|null, operations_known, stale, stage_stale, stage_read_at, read_at, error?}` | Tarjeta. **Orden dentro de la celda = orden recibido** (DSDD ya ordena por prioridad descendente y fuente). |
| `tasks[].state` | enum del esquema o `null` (task en error sin etapa previa) | Columna; fuera de enum o `null` → «Otros». |
| `tasks[].blockers[]` | `{kind: dependency\|finding, ref, message, short≤140}`; `ref` de `finding` = ID del hallazgo (`snapshot_derived.py:90` del pin) | Avisos dependencia / bloqueo registrado; otro `kind` → D10. |
| `tasks[].phases` | `{total, completed[], pending[], blocked_by\|null, current\|null, ready\|null, ready_known, blocked_by_unknown}` | `n/m fases` = `completed.length/total`; **`ready` es `null` salvo productor futuro** → no se muestra «fase lista» ni se deduce de `pending`/`blocked_by`. `current` solo si lo trae el contrato. |
| `view.findings[]` | `{id, proposal, summary, blocking, phase\|null, repo, task, affected[{task, repo, accredited, phase_accredited}], stale?}` | Aviso de fase en la tarjeta y zona global. **No hay campo `resolved`** en el contrato real: la vista no filtra por él. |
| `view.operations[]` | `{id, subcommand, line, state, kind: question\|role\|blocked\|interrupted\|running, updated_at, age_s, age_s_at_read, task\|null{key, accredited:true}, reason, short, pending\|null, stale?}` | Zona «Requiere atención» y marca en la tarjeta (unión por `task.operations` ↔ `operations[].id` y `operations[].task.key`). |
| `view.opening[]` | `{ref, status, title\|null, updated_at\|null, error?, stale?}` | Zona de apertura; título `null` → `ref`. |
| `view.components` | `{product, proposals, tasks, sprints, plans, findings, operations, drafts}` cada uno `{status: ok\|error\|not-implemented, errors[], read_at, last_ok_at}` | Distinguir «no se pudo leer» de «no hay» en cada zona (§5). |
| `view.consistency`, `view.harness` | `{stable, attempts, changed[]}`, `{version, commit, local_changes, dirty_hash}` | Barra: «posiblemente inconsistente», commit corto del harness. |
| `status` | `{overall: starting\|ok\|partial\|failed, last_complete_at, last_cycle{started_at, duration_ms, ok, error_code, exit_code}, cycle_running, slow, interval_s, backoff_s, possibly_inconsistent, notices[{code, message}]}` | Barra de estado y causa del fallo. Códigos de aviso: `compat-mismatch`, `stale-units`, `slow`. |
| `report` | `null` o `{kind, markdown}` | Informe copiable en `<details>`/`<pre>` (solo `textContent`). |

**Aún inexistente en el contrato** (no se pinta ni se inventa): `unclassified`, `resolved`, `ready` con valor, causa de confirmación de `deliver`, umbral de obsolescencia, límite del plazo externo (`timeout_for` solo existe en `runner.py`; la vista **no** lo duplica).

---

## 4. Diseño

### 4.1 Estructura de ficheros

```
src/dsdd_visual/static/
  index.html     # esqueleto + <noscript>; scripts y css externos; sin atributos style ni on*
  app.css        # tokens de color (claro/oscuro), layout, sticky, compacto, foco, sin animaciones
  model.js       # puro: sin DOM ni red ni Date.now(); recibe nowMs. Expone globalThis.DsddModel
                 #   y, si existe `module`, module.exports (para node --test)
  render.js      # DOM a partir de la salida de model.js; solo createElement/textContent/classList/setAttribute whitelisted
  status.js      # arranque, sondeo, refresco, reloj de edades, conservación de estado de UI
  favicon.svg
```

`index.html` carga `model.js`, `render.js`, `status.js` con `defer` **en ese orden**. `lang="es"`, `<meta name="viewport" content="width=device-width, initial-scale=1">`, `<meta name="color-scheme" content="light dark">`, `<title>DSDD Visual</title>` (el script lo cambia a `<estado> · <producto> — DSDD Visual`).

### 4.2 Servidor (`server.py`, único cambio de Python)

Sustituir el `if self.path in ('/','/static/status.js')` por una **lista cerrada**:

| Ruta | Fichero | Content-Type |
|---|---|---|
| `/` | `index.html` | `text/html; charset=utf-8` |
| `/static/app.css` | `app.css` | `text/css; charset=utf-8` |
| `/static/model.js`, `/static/render.js`, `/static/status.js` | idem | `text/javascript; charset=utf-8` |
| `/static/favicon.svg` | `favicon.svg` | `image/svg+xml` |

Sin cadena de consulta, sin `..`, sin listado, `HEAD`→405, cabeceras de seguridad ya existentes en toda respuesta. Se mantiene `GET /api/snapshot` y `GET /api/refresh`. Actualizar `docs/api.md` («Solo se aceptan `GET /`, `GET /static/{app.css,model.js,render.js,status.js,favicon.svg}`, …»). Pruebas T100–T103 (§5.2).

### 4.3 Modelo puro (`model.js`)

Funciones (nombres orientativos; la forma de salida es normativa):

- `safeText(value, limit)`: `String(value ?? '')`; elimina C0/C1 salvo `\n`, DEL, controles bidireccionales U+202A–U+202E y U+2066–U+2069; recorta a `limit` code points añadiendo `…`. `short(text)` ≤ **140** (primera línea). Texto completo ≤ 4000 con `[recortado]`.
- `ageSeconds(entity, nowMs)` y `formatAge(seconds)` (D9). Operaciones usan `age_s_at_read`; unidades conservadas usan `read_at`/`stage_read_at`/`components.*.last_ok_at`; fechas ilegibles → «hace tiempo desconocido», no 0.
- `columnOf(state)`: `pending|planning+draft|planned|implementing|implemented|integrated|cancelled|other`. `draft` y `planning` comparten columna «Planificando» y la tarjeta muestra su estado crudo.
- `cardOf(task, ctx)` → `{key, title, id, state, column, sprintLabel, phasesText\|null, avisos[], detail[], stale{stage,unit,age}}` con `avisos` tipados y ordenados: `finding-phase`, `question`, `operation`, `blocker-finding`, `blocker-dependency`, `blocker-unclassified`, `blockers-unknown`. Cada aviso: `{type, label, short≤140, full, ageSeconds?, stale?}`.
- `buildBoard(payload, nowMs)` → `{status, banners, columns[8], lanes[], summary, zones}` con lanes en orden de `product.repos` y proposals recibidas.
- `describeStatus(status, nowMs)` y `cycleError(status)` (§4.6).

Reglas de aviso (cada una con prueba en capa de modelo, §5.2):

| Aviso | Condición | Texto breve | Notas |
|---|---|---|---|
| Dependencia | `blockers[kind=dependency]` | «Espera a T03 · <estado vivo>» | Estado vivo = `state` de la task `proposal/ref/<mismo repo>` si existe en la vista; si no existe, **no se escribe estado** (no se inventa). |
| Bloqueo registrado | `kind=finding` | «<id>: <short>» | `short` de DSDD. |
| Sin clasificar | otro `kind` o `kind` ausente | «Bloqueo sin clasificar: <short>» | D10; el completo en el desplegable. |
| Bloqueos desconocidos | `!blockers_known` (incluye `blockers` `null`) | «Bloqueos desconocidos» | **Nunca** «sin bloqueos». Si `blockers` trae elementos parciales, se listan además. |
| Espera de usuario | operación asociada `kind=question` | «Pregunta pendiente · hace X» | Edad siempre visible. |
| Otras operaciones asociadas | `role` «Rol pendiente», `blocked` «Operación bloqueada», `interrupted`, `running` «En curso» | + edad | `actor` jamás se muestra como quien espera. |
| Hallazgo de fase | `id ∈ task.phase_findings` **y** el hallazgo tiene `affected` con `(task,repo)` de la tarjeta y `accredited && phase_accredited` | «Hallazgo de fase <fase>: <id> <resumen corto>» | Sin acreditación → solo zona global (§6.3). `phase_findings` `null` → solo «Bloqueos desconocidos». |
| Siguiente acción | `action_known && action` | línea neutra «Siguiente: <action.id>» sin resaltar (O3) | `!action_known` → nada (no «ninguna»). |
| Operaciones desconocidas | `!operations_known` | «Operaciones desconocidas» | |
| Fases | `phases` ≠ `null` | «n/m fases» | `plan_status=error`/`!phases_known` → «Fases desconocidas»; `plan_status=none` → nada. |

Contadores (**solo con valores conocidos; lo desconocido se cuenta aparte, no como 0**): tasks por columna conocida; «estado desconocido: N»; tasks con aviso (≥1 aviso conocido); «bloqueos desconocidos: N»; operaciones por `kind`; sprints listos / no listos / desconocidos; hallazgos globales.

### 4.4 Tablero y diseño visual

- **App shell** (`body` altura `100dvh`, rejilla): barra de estado (fija arriba, fuera del scroll del tablero) → zonas plegables → `#board`. Si el viewport es muy bajo el body desplaza; el tablero conserva ≥ 200 px de alto con las cuatro zonas abiertas (cada zona abierta con `max-height: 35vh` y scroll propio).
- **`#board`**: `role="region"`, `aria-label="Tablero de tasks"`, `tabindex="0"`, `overflow:auto`. Tabla con `<caption>` (solo lectores), `thead th[scope=col]` (`position:sticky; top:0`), `tbody th[scope=row]` (`sticky; left:0`) y la esquina `sticky` en ambos ejes con `z-index` superior. Columnas con `min-width` **170 px** (150 px compacto); cabecera con nombre y cuenta conocida.
- **Siete columnas fijas + «Otros»**: Pendiente · Planificando (`planning`,`draft`) · Planificada · Implementando · Implementada · Integrada · Cancelada. **«Otros (estado desconocido)» solo existe si hay ≥ 1 task** (última columna); sin sobrescritura de columnas.
- **Lane**: una fila por (repo, proposal) con tasks; la cabecera de fila muestra repo (negrita) y proposal (id + título recortado a 2 líneas; texto completo accesible en el desplegable de la propia cabecera). Sin `rowspan` (rompe `sticky`).
- **Tarjeta** = `<li>` con `<details>`: el `<summary>` lleva `id` de la task, título (máx. 3 líneas con `line-clamp`, `overflow-wrap:anywhere`), insignia de estado en texto, etiqueta de sprint y `n/m fases`; los avisos van **fuera** del `<details>` (siempre visibles, breves); el desplegable contiene el texto completo de cada aviso, `commit`, `depends_on`, `action.command`, `plan_status` y errores de unidad.
- **Avisos separados y distinguibles sin depender del color**: cada tipo = glifo + rótulo en texto + borde de estilo distinto (sólido, discontinuo, doble, punteado) + clase `aviso--<tipo>`. Lo conservado/obsoleto de lectura lleva «dato anterior · hace X» y borde diagonal/rayado, **no** atenuación por edad de la espera.
- **Compacto (< 700 px de viewport)**: columnas 150 px, cabecera de fila estrecha, sprint y fases pasan al desplegable, zonas apiladas a ancho completo, información secundaria de la barra tras un `<details>`.
- **Sin animaciones ni transiciones** (cubre `prefers-reduced-motion` por construcción). Modo claro y oscuro por tokens (`prefers-color-scheme`), `color-scheme: light dark`.

### 4.5 Zonas, resumen, sprints y barra de estado

- **Requiere atención** (`<details>`, abierta si hay elementos): todas las operaciones de `view.operations` (todas son «no completadas» en el contrato), con rótulo de `kind` (Pregunta pendiente · Rol pendiente — no necesariamente el usuario · Bloqueada · Interrumpida · En curso), `line`, tarea (clave literal), **edad**, `short` y completo desplegable. Orden recibido. Operación de `deliver` bloqueada = «Bloqueada» genérica (U14). `components.operations.status=error` → aviso «lista posiblemente incompleta; última lectura correcta hace X»; operaciones `stale` → «dato anterior».
- **Proposals en apertura**: `title` (o `ref`), fecha/edad de `updated_at` (mtime del borrador; el desplegable lo aclara). `components.drafts.status=error` → **aviso con antigüedad, jamás «ninguna»**; elemento con `status=error` → «Borrador ilegible» + dato anterior si lo hay.
- **Hallazgos globales**: todo hallazgo de `view.findings` que **no** aparezca en ninguna tarjeta (ni como bloqueo `finding` por `ref`, ni como hallazgo de fase acreditado): referencia literal (`id`, `proposal`, `repo/task`, `phase`), resumen, «bloqueante»/«no bloqueante». `components.findings` en error → aviso, y las tarjetas muestran «Bloqueos desconocidos».
- **Sprints** (resumen por proposal; en `<details>`): por sprint `integrated/total` (`null` → `?/total`), «listo para probar: sí/no/desconocido», `note` de DSDD tal cual (con cancelada), y «Sprint único (implícito)». Sin resultados de pruebas de `deliver`.
- **Resumen global** (línea bajo la barra): contadores de §4.3, cada desconocido rotulado aparte.
- **Barra de estado** (`<header role="banner">`; el estado cambia un `aria-live="polite"` oculto, **no** los relojes): producto; estado `ok/parcial/fallido/arrancando` en texto; «Última lectura completa: HH:MM:SS · hace X» (`last_complete_at` `null` → «aún ninguna»); «Actualizando…» si `cycle_running`; «Posiblemente inconsistente» si `possibly_inconsistent`; avisos de `notices` con su `message`; commit corto del harness y `local_changes`; intervalo; «Reintento espaciado: hasta N s» si `backoff_s>0`; botón **Actualizar ahora**; si `report`, «Informe de diagnóstico» (`<details>`+`<pre>` con `textContent` y botón «Copiar» con captura de rechazo: «no se pudo copiar; selecciona el texto»).

### 4.6 Plazo externo, fallos de ciclo y conexión

**Fallos del ciclo (los publica F4 en `status.last_cycle`):** la vista traduce `error_code` con una tabla cerrada y, para un código desconocido, muestra el literal. Siempre muestra `exit_code` y `duration_ms`.

| `error_code` | Texto en la barra |
|---|---|
| `visor-timeout` | «El visor terminó el proceso de `snapshot` por superar su plazo externo (duración N s). No hay datos nuevos.» |
| `cycle-timeout` | «DSDD agotó su propio plazo interno (exit 5).» |
| `output-too-large`, `json-invalid`, `runner-unavailable` | texto breve de cada causa |
| `harness-failed` | «DSDD terminó con error (exit N); ver informe.» |
| `contract-invalid`, `schema-unsupported`, `contract-duplicate-key` | «El contrato recibido no es válido/compatible; no se fusionó.» |
| `scope-unavailable`, `product-identity-changed` | «No se pudo identificar el alcance; se conserva la vista anterior.» |

- Tras un fallo se **mantiene la vista anterior completa** y se añade el banner «Mostrando datos conservados de la última lectura correcta (hace X)»; las unidades con `stale`/`stage_stale` llevan su marca. `overall=failed` describe el **último ciclo**, no el tablero.
- `backoff_s > 0` → «Fallo persistente: reintentos espaciados (siguiente en ≤ N s)»; `backoff_s = 0` y fallo → «Fallo transitorio: se reintenta en el siguiente ciclo». `slow` → aviso «Ciclo lento (N s)» (ya viene en `notices`).
- La vista **no duplica** `timeout_for`/`budget_for` y no promete un límite numérico (queda documentado como límite: el plazo real depende de `--interval`).

**Conexión navegador ↔ servicio local** (distinta del ciclo): constantes al inicio de `status.js`: `POLL_MS=3000`, `FETCH_TIMEOUT_MS=8000` (`AbortController`), `AGE_TICK_MS=1000`, `SELECTION_DEFER_MAX_MS=30000`.
- Sondeo cada `POLL_MS` con `fetch('/api/snapshot', {cache:'no-store'})`; solo se reconstruye si cambia `generation`. Al volver la pestaña a primer plano (`visibilitychange`) se sondea de inmediato.
- Tras **2 fallos seguidos** (red, timeout de 8 s, HTTP ≠ 200, JSON ilegible) aparece «Sin conexión con el servicio local — último dato recibido hace X» y **se conserva el último render**. HTTP 403 → «El servicio solo acepta `127.0.0.1:<puerto>` o `localhost:<puerto>`». Al recuperarse el banner se retira.
- **Actualizar ahora**: `GET /api/refresh`; `accepted:false, running` → «Ya hay un ciclo en curso», `too-soon` → «Espera un momento»; `accepted:true` → sondeo cada 500 ms hasta cambio de `generation` o 15 s. Botón deshabilitado mientras la petición está en vuelo o `cycle_running`. Resultados anunciados en la región `aria-live`.
- **Reconstrucción sin pérdida de estado de UI**: antes de reconstruir se guardan `scrollLeft/scrollTop` de `#board`, los `<details>` abiertos (por clave de task y por zona) y el elemento enfocado (`data-key`); después se restauran. **Si hay texto seleccionado dentro de la app, se difiere la reconstrucción hasta `SELECTION_DEFER_MAX_MS`** y se aplica la última `generation`.
- Las edades se actualizan cada `AGE_TICK_MS` solo en nodos marcados (`data-age-*`), sin reconstruir ni anunciar.

### 4.7 Accesibilidad (medible, §6)

Marcos: un único `h1`; `header`/`main`/regiones con `aria-labelledby`; enlace «Saltar al tablero» como primer elemento enfocable; `#board` enfocable con teclado (flechas desplazan); todo control operable con Tab/Enter/Espacio (`<button>`, `<details>`); `:focus-visible` con contorno ≥ 2 px y contraste ≥ 3:1; nombres accesibles en botones y regiones; no se transmite información solo por color; `<time datetime>` no es necesario (las edades son texto); el cambio de estado global se anuncia **una vez** por transición, sin spam por reloj. Contraste: texto normal ≥ **4,5:1** y componentes/bordes/foco ≥ **3:1**, **en claro y oscuro**, calculado sobre los pares de tokens de `app.css` (test Python, §5.2 T102) y muestreado en el DOM real (§6, `contrast`). Zoom 200 % sin pérdida de funcionalidad se deja al protocolo manual (§8).

---

## 5. Estados desconocidos y conservados: matriz normativa

| Situación (origen) | Qué muestra la vista | Qué nunca muestra |
|---|---|---|
| `tasks[].state` `null`/fuera de enum | Tarjeta en «Otros (estado desconocido)» con el valor literal | Cualquier columna conocida |
| `blockers` `null` o `!blockers_known` | «Bloqueos desconocidos» (y los parciales si los hay) | «Sin bloqueos» |
| `!action_known` | Nada | «Sin acción»/«ninguna» |
| `phases` `null`, `plan_status=error` | «Fases desconocidas» | `0/0` |
| `phases.ready` `null`, `blocked_by_unknown` | Nada sobre fases listas | Fase lista deducida |
| `!operations_known` | «Operaciones desconocidas» | Lista vacía |
| sprint `integrated`/`ready_to_test` `null` | `?/total`, «desconocido» | `0/total`, «no» |
| `components.drafts` error | Aviso con `last_ok_at` | «Ninguna proposal en apertura» |
| `components.findings` error | Aviso en zona + «Bloqueos desconocidos» en tarjetas | «Sin hallazgos» |
| `components.operations` error | Aviso «lista posiblemente incompleta» | «Nada requiere atención» |
| `stale` / `stage_stale` | «dato anterior · hace X» (`read_at`/`stage_read_at`) | Datos viejos como vigentes |
| `consistency.stable=false` | «Posiblemente inconsistente» | «Coherente» como garantía con `stable=true` |
| `harness.commit` ≠ pin (`compat-mismatch`) | Aviso con el `message` | — |
| `view` `null` | «Sin datos todavía» + estado | Tablero vacío sin explicación |

---

## 6. Orden de implementación y pruebas

### 6.1 Orden

| Paso | Contenido | Comprobación al terminar |
|---|---|---|
| **S0** | Admisión: HEAD de `visual-snapshot` vs pin (si difiere, se registra y se **usa el clon del pin**); huellas antes/después de R1 (`docs/`, `fixtures/`, `contract/`, `compat/`, fuentes de F4) y de las tres worktrees; `python -m unittest discover -s tests` verde como línea base (F4: 29 pruebas); `node --version`; `orca status --json`; clon del pin; copia de la caché de `uv` a `/private/tmp/dsdd-visual-f5/uv-cache`. | `evidencia/entorno/{antes,despues,comparacion}.txt`, `base-g3.txt` |
| **S1** | **Modelo puro** (`model.js`) + casos (`tests/support/view_cases.py`) + `tests/js/*.test.js` + wrapper `tests/test_model_js.py`. | T200–T240 |
| **S2** | `server.py` lista estática, `docs/api.md`, favicon, pruebas T100–T103. | `unittest` verde |
| **S3** | `index.html`, `app.css`, `render.js`, `status.js`: barra, tablero, zonas, conservación de estado de UI. | pruebas de §6.2 (b) y búsqueda R4 |
| **S4** | `scripts/browser_check.py` + sondas; ejecutar en Orca (3 anchos, hostil, parcial, vivo, plazo, accesibilidad, consola). | `evidencia/navegador/` |
| **S5** | E2E único con DSDD real (E19) + comprobación de DOM en Orca. | `evidencia/e2e/` |
| **S6** | G3 completo ×3, huellas finales, documentación (`README`, `CLAUDE.md`, `AGENTS.md`, `api.md`), `protocolo-manual.md`, informe, manifiesto. | `evidencia/g3/`, `manifiesto-sha256.txt` |

### 6.2 Pruebas

**(a) Python hermético (`unittest discover -s tests -v`, sin Orca, sin salto)**

| ID | Prueba | Comprueba |
|---|---|---|
| T100 | `tests/test_server_static.py` | Cada ruta de §4.2: 200, `Content-Type` exacto, CSP, `nosniff`, `no-store`, `Referrer-Policy`, sin `Access-Control-*`; `GET /static/x`, `/static/../server.py`, `/static/app.css?x=1`, `/static/%2e%2e/`, `/favicon.ico`, `/static/` → 404; `HEAD`/`POST` → 405; Host/Origin hostiles → 403 también en estáticos |
| T101 | `tests/test_static_safety.py` | Búsqueda de **todo** lo prohibido en R4 sobre `static/*` (regex por patrón con ruta y línea); `index.html` sin script/estilo en línea, sin `on*=`, sin `style=`; recursos solo `/static/...` |
| T102 | `tests/test_contrast.py` | Parsea los tokens `:root` de `app.css` en claro y oscuro (bloque `@media (prefers-color-scheme: dark)`) y calcula WCAG para la lista cerrada de pares texto/fondo, borde/fondo y foco/fondo; ≥ 4,5 / 3 |
| T103 | `tests/test_index_structure.py` | `lang=es`, un `h1`, `viewport`, skip-link con destino existente, `#board` con `role/aria-label/tabindex`, orden de `defer`, ausencia de ids duplicados |
| T104 | `tests/test_view_cases.py` | **Todo** caso de `view_cases.py` pasa `validate()` y `merge()` y el sobre tiene `{generation, published_at, status, view, report}` (los casos son forma real, no inventada) |
| T105 | `tests/test_api_doc.py` | Toda ruta servida (T100) aparece en `docs/api.md` y viceversa |
| T106 | `tests/test_model_js.py` | Genera `cases.json` en un directorio temporal, ejecuta `node --test tests/js` con `DSDD_CASES=<ruta>`, falla si `node` falta o algún caso falla; imprime los nombres |

**(b) Capa de modelo en node (`tests/js/model.test.js`; casos de `view_cases.py` vía `merge()` real; relojes inyectados)**

| ID | Caso |
|---|---|
| T200 | Siete columnas + `planning`/`draft` juntas con estado crudo visible; orden de lanes por `product.repos`; repo ausente → al final con aviso |
| T201 | Estado `null` y estado fuera de enum → «Otros»; columna «Otros» solo si hay ≥ 1; sin sobrescritura |
| T202 | Dependencia con estado vivo; dependencia ausente → sin estado inventado |
| T203 | Bloqueo `finding` (`ref` = id); `kind` desconocido y ausente → «Sin clasificar» (D10) |
| T204 | `blockers` `null` / `blockers_incomplete` → «Bloqueos desconocidos», nunca vacío; parciales listados |
| T205 | Pregunta pendiente con edad viva = `age_s_at_read + Δ`; `role`/`blocked`/`interrupted`/`running` con su rótulo; operación no asociada solo en la zona |
| T206 | **E23:** operación de 5 s y de 5 h → misma clase, mismo orden relativo recibido, ninguna marca de obsolescencia; `running` antigua con la nota de D9 |
| T207 | Hallazgo de fase: acreditado → tarjeta; no acreditado, de task integrada/cancelada o no encontrado → solo zona global con referencia literal |
| T208 | `short` ≤ 140 (recorta además lo que exceda), completo ≤ 4000 con `[recortado]`; primera línea |
| T209 | `safeText`: controles C0/C1, bidi U+202E/U+2066, ceros anchos, 1 MB de texto, `null`/número/objeto como valor |
| T210 | Proposals/sprints: implícito rotulado, `integrated null`→`?/total`, `ready_to_test null`→desconocido, `note` de cancelada tal cual; otra proposal sin cambios |
| T211 | **E20:** `phases` con `ready` `null` → sin «fase lista»; `current` solo si lo trae el contrato; `blocked_by null` → desconocido; `n/m` desde `completed.length/total`; `plan_status` `none`/`error` |
| T212 | Contadores solo con conocidos; desconocidos aparte (estado, bloqueos, sprints, operaciones) |
| T213 | Zonas con componente en error (`drafts`, `findings`, `operations`) → aviso con `last_ok_at`, no «ninguna/sin» |
| T214 | `stale`/`stage_stale`: marca «dato anterior» con edad de `read_at`/`stage_read_at`; no se mezcla con la edad de operaciones |
| T215 | `describeStatus`: `ok/partial/failed/starting`, `last_complete_at` `null`, `possibly_inconsistent`, `notices` (`compat-mismatch`, `stale-units`, `slow`), `backoff_s` |
| T216 | `cycleError`: cada código de §4.6 y un código desconocido (literal); `visor-timeout` muestra duración y exit; `cycle-timeout` distinto de `visor-timeout`; fallo con `backoff_s=0` vs `>0` |
| T217 | `formatAge`: 0, 59, 60, 3599, 3600, 90061 s; negativos y `NaN` → «desconocida» |
| T218 | `view` `null` → «Sin datos todavía» |
| T219 | Unicidad: dos tasks con mismo `id` en repos o proposals distintos no se mezclan (E4) |
| T220–T240 | Reservados a Codex para casos que descubra (se numeran en su informe) |

**(c) Navegador (`scripts/browser_check.py`, ver §7)** y **(d) E2E (`tests/support/e2e_board.py`, §7.4)**.

---

## 7. Navegador de Orca: procedimiento exacto (D1, R5)

### 7.1 Arnés

`scripts/browser_check.py [--repeat N] [--out DIR] [--scenario NAME]`:

1. Construye cada escenario con `view_cases.py` y lo sirve con la **clase `Server` real** (mismas cabeceras y CSP que producción) sobre un `Cycle` de pruebas cuyo `current()` devuelve el sobre actual; el script mismo muta el sobre entre llamadas (mismo proceso).
2. `orca status --json`; si el runtime no está `ready` → imprime `NO VERIFICADO: <motivo>` y **sale con 3**.
3. `orca tab create --url http://127.0.0.1:<puerto>/ --json` → toma el `--page` de la respuesta (si el campo difiere, `orca tab list --json` y se registra cuál). Todo comando usa `--page <id> --json`; cada comando, código de salida y respuesta se guarda en `mediciones.json` (como `fixtures/s1/measure.py`).
4. Por ancho **600, 900 y 1400** (`orca viewport --page <id> --width W --height 800`): sondas por `orca eval --expression` (expresiones < 4 KB), `orca snapshot --json` (accesibilidad), `orca screenshot`, `orca console --limit 100`.
5. `finally`: `orca tab close --page <id>`, parada del servidor. Sale 0 solo si **todas** las comprobaciones pasan; 1 si alguna falla; 3 si el entorno impide verificar.

**Límites ya conocidos de S1 (Orca 1.4.290):** `orca scroll --direction` solo admite `up|down` y `down` no movió el contenedor. El desplazamiento se prueba con `eval` (`board.scrollBy/scrollTo`) **y** se registra además el resultado de `orca scroll` sin darlo por prueba. La CLI no simula gestos de trackpad ni mide el panel real (§8).

### 7.2 Escenarios y comprobaciones

| Escenario | Datos | Comprobaciones (todas con valor numérico/texto exacto) |
|---|---|---|
| `mix` | E3/E19 sintético vía `merge()` (7 estados, avisos de los 6 tipos, sprints, apertura, atención) | N tarjetas = N tasks; cada aviso presente con su rótulo y glifo; `short` ≤ 140; texto completo al abrir el `<details>`; `aviso--<tipo>` distintos (estilos computados distintos); `actor` ausente; edad visible en toda espera; sin `style` inline en el DOM salvo CSSOM permitido |
| `wide8` | `mix` + 3 tasks con estado desconocido | 8 columnas; a **1400** `scrollWidth > clientWidth` y `scrollBy` efectivo |
| `tall` | 3 repos × 2 proposals, ≥ 60 tasks | `scrollHeight > clientHeight`; `scrollTop` cambia tras `scrollTo`; `board.clientHeight ≥ 200` con las zonas abiertas |
| `hostile` | Títulos, motivos, hallazgos, preguntas, proposals, repos y `ref` con `<script>alert(1)</script>`, `"><img src=x onerror=window.__pwned=1>`, `javascript:`, `</details><h1>`, U+202E, ceros anchos y 200 000 caracteres | `window.__pwned` indefinido; `document.querySelectorAll('script')` = los 3 esperados; ningún `img`/`iframe`/`a[href^=javascript]`; el texto literal `<script>` aparece como texto; ancho de página sin desbordamiento; cabecera `sticky` intacta |
| `partial` | `findings` caído, `tasks` conservadas, `drafts` caído, `operations` caído, `unstable`, `compat-mismatch`, `slow` | «Bloqueos desconocidos» en todas las tarjetas afectadas; avisos de zona con antigüedad; barra `parcial`; vista no vacía (F5-A6) |
| `failed` | Ciclo fallido con `visor-timeout` (y otro con `cycle-timeout`, `harness-failed`, `schema-unsupported`) sobre vista previa | Vista previa intacta + banner de datos conservados + texto del código + duración/exit + informe en `<pre>` con `textContent`; `overall=failed` |
| `live` | Tres generaciones sucesivas: abrir tarjeta, desplazar, enfocar, cambiar un estado; luego refresco | Tarjeta abierta, `scrollLeft/Top` y foco conservados tras reconstruir; tarjeta cambia de columna; edades avanzan sin reconstruir; selección activa difiere la reconstrucción (≤ 30 s) |
| `refresh` | Botón «Actualizar ahora» con `accepted:true`, `running`, `too-soon` | Mensajes correctos, botón deshabilitado en vuelo |
| `stall` | El servidor tarda > 8 s en `/api/snapshot` y luego devuelve 500, y luego recupera | «Sin conexión con el servicio local» tras 2 fallos conservando el render; se retira al recuperar |
| `a11y` | `mix` | Un `h1`; skip-link enfoca `#board`; `#board` alcanzable con Tab; nombre accesible en cada botón/región (de `orca snapshot`); contraste muestreado ≥ 4,5 en todo nodo de texto visible (algoritmo: color de texto compuesto sobre el primer fondo opaco ancestro); foco visible (contorno computado ≥ 2 px) |
| `sticky` | `tall` y `wide8` a 600/900/1400 | Tras `scrollBy(400,400)`: `thead th` `top` == `top` del contenedor y `tbody th` `left` == `left` del contenedor (misma medición que S1) |
| `console` | todos | `orca console` sin errores ni avisos CSP en ningún escenario |
| `render` | 200 tasks sintéticas | Reconstrucción medida con `performance.now()` registrada; **< 1000 ms** (umbral amplio contra patologías, no objetivo de rendimiento) |

`--repeat 3` ejecuta todo tres veces consecutivas (F5-A1); cualquier resultado distinto entre repeticiones es fallo.

### 7.3 Evidencia del navegador

`docs/fases/F5/evidencia/navegador/{mediciones.json,resumen.md,screenshot-<escenario>-<ancho>.png,snapshot-a11y.json,console.json}`. Las capturas son evidencia de regresión, **no oráculo**. `resumen.md` lista comando, versión de Orca, ancho, resultado y los comandos que la CLI no pudo ejecutar.

### 7.4 E2E único con DSDD real (F5-A8)

`tests/support/e2e_board.py` (patrón de `tests/support/e2e.py`): construye el preset **e19** con `fixtures/build_fixture.py --preset e19 --dsdd /private/tmp/dsdd-visual-f5/dsdd-pin` (con `PYTHONDONTWRITEBYTECODE=1` y el Python del `.venv` de DSDD), arranca el visor instalado (`uv tool install --offline --editable` en directorios temporales como en F4) con `UV_OFFLINE=1` y la caché copiada, abre la URL en una pestaña de Orca y comprueba contra `/api/snapshot`: nº de tarjetas = `len(view.tasks)`; cuenta por columna = recuento por `state`; ≥ 3 en `implementing`, ≥ 1 integrada, implementada, cancelada y ≥ 1 hallazgo de fase mostrado (acreditado o global según el contrato); dependencias bloqueadas visibles; 0 errores de consola; huella de contenido del fixture idéntica antes y después (no escribe). **Una sola prueba**; no repite casos combinatorios. Si el HEAD del clon no es el pin, se aborta y se registra.

---

## 8. Criterios de aceptación

La autoverificación la hace Codex y el informe lo dice así. **Ningún criterio se marca «cumple» sin comando y salida enlazados.**

| ID | Criterio | Verificación | Evidencia |
|---|---|---|---|
| **F5-A1** | **G3 completo sin intermitencias.** `PYTHONPATH=src python -m unittest discover -s tests -v` (incluye T100–T106 y los casos node): 0 fallos/errores/saltos, IDs listados, **3 ejecuciones consecutivas** iguales; y `python scripts/browser_check.py --repeat 3` con código 0 (o `NO VERIFICADO` con el motivo si Orca no está accesible, que **no** cuenta como cumple). | comandos | `g3/`, `navegador/` |
| **F5-A2** | **Salida segura.** `hostile` y T101: texto literal, CSP y `nosniff` en todas las respuestas, **0** coincidencias de R4 en `static/`, `window.__pwned` indefinido, `script` = 3. | T101, `hostile` | `g3/`, `navegador/` |
| **F5-A3** | **Geometría.** A 600/900/1400: `scrollWidth > clientWidth` (≥ 600/900 con 7 columnas; 1400 con `wide8`), `scrollHeight > clientHeight` en `tall`, `scrollBy/scrollTo` cambia `scrollLeft/scrollTop`, cabeceras y etiquetas de lane `sticky` (diferencia 0 px respecto al contenedor), `documentElement.scrollWidth == innerWidth` (sin desbordamiento de página). | `sticky`, `wide8`, `tall` | `navegador/mediciones.json` |
| **F5-A4** | **Avisos.** Para cada tipo de §4.3: presencia (modelo T202–T207 y DOM `mix`), `short` ≤ 140, completo al desplegar, marca distinta (glifo + rótulo + estilo computado distinto), `actor` ausente, edad en toda espera, E23 sin atenuación/agrupación. | T202–T208 + `mix` | `g3/`, `navegador/` |
| **F5-A5** | **Zonas, resumen, sprints.** Coinciden con la instantánea en E1–E12 y E20–E23 (cubiertos en capa de modelo con casos de `view_cases.py` y comprobados una vez en `mix`); desconocidos contados aparte (T212). | T200–T213 | `g3/` |
| **F5-A6** | **Parcial/fallido.** Barra con estado, última lectura completa y edad viva; vista no vacía; datos conservados marcados; causa del fallo con duración y exit, incluido **`visor-timeout`**; conexión caída distinguida del fallo de ciclo; «Actualizar ahora» con sus tres respuestas. | T215–T216, `partial`, `failed`, `refresh`, `stall` | `g3/`, `navegador/` |
| **F5-A7** | **Orca por CLI.** Pestaña abierta con la URL local, `snapshot` de accesibilidad, capturas a los tres anchos y **consola sin errores**; o constancia razonada de cada comando que no pudo ejecutarse (S1: `scroll` limitado). | `browser_check.py` | `navegador/` |
| **F5-A8** | **Una sola prueba E2E con DSDD real** (§7.4) y los casos combinatorios solo en su capa. | `e2e_board.py` | `e2e/` |
| **F5-A9** | **Servidor y API documentada.** T100/T105 pasan; `docs/api.md` lista las rutas reales; no hay otro cambio en Python salvo `server.py`. | T100, T105, `diff` | `g3/`, `entorno/` |
| **F5-A10** | **Aislamiento y preservación.** Huella de contenido idéntica antes/después de: `docs/` fuera de `F5/`, `fixtures/`, `contract/`, `compat/`, `scripts/sync_contract.py`, módulos de F4 salvo `server.py`; HEAD y `git status` de `main`, `DSDD-2` y `visual-snapshot` idénticos; estado y caché reales de DSDD sin cambios; `scripts/sync_contract.py --check` sigue coincidiendo con el pin; ningún `git add`/commit. | procedimiento de S0/S6 | `entorno/` |
| **F5-A11** | **Entregables.** `informe-implementacion.md` y `hallazgos-para-F6.md` presentes; `protocolo-manual.md`; manifiesto SHA-256; búsqueda de atribución a la IA = 0; toda carpeta de evidencia citada existe; el informe **no** contiene «OK», declara F2–F5 **no auditadas** y lista lo pendiente (§9). | `grep` + listado | `manifiesto-sha256.txt` |

---

## 9. Qué sigue pendiente (no bloquea el trabajo independiente de F5)

Todo esto consta como `PENDIENTE-USUARIO` o `NO VERIFICADO` y **no** se declara cumplido por las pruebas automáticas ni impide implementar y autoverificar §6:

| Pendiente | Por qué | Qué hace Codex |
|---|---|---|
| **S1 manual** (panel real de Orca ≥ 50 %, trackpad en ambos ejes, persistencia de la pestaña) | Solo el usuario puede medirlo; el protocolo de F0 sigue sin respuesta | Escribe `docs/fases/F5/protocolo-manual.md` actualizado (URL a abrir, comandos para servir el escenario `mix` y `wide8`, medidas a anotar, captura); no lo da por hecho |
| **Apariencia y ergonomía finales**, zoom 200 %, modo oscuro a ojo, **lector de pantalla (VoiceOver)** y recorrido solo con teclado | Juicio humano | Añade esos puntos al protocolo con casillas vacías |
| **Producto DSDD real** (S4 real; resolución por skill) | No existe hoy en la máquina | El E2E usa un producto sintético; el informe lo dice |
| **Otros navegadores** (Safari, Firefox, Chrome) | Orca es el único navegador automatizable sin descargas (D1) | Declarar «solo Orca/Chromium integrado» |
| **Integración de la rama de DSDD** y el primer commit de DSDD-Visual | Decisión del usuario | No se hace |
| **Auditoría independiente** de F2–F5 | El usuario la excluyó de este ciclo | No se hace ni se simula |

**Limitaciones heredadas y vigentes (se muestran, no se corrigen):** `stable` no garantiza atomicidad ni detecta ABA; `blocked_by: null` y `ready` desconocido no se convierten en vacío; un finding ambiguo con `retryable` no genera bucles; F2/F3/F4 sin auditar y A2/A4/A5/A6/A10 de F4 «no verificados íntegramente» (cliente HTTP lento, cabecera enorme, SIGTERM durante ciclo, etc.); sin cierre de DSDD (`cierre: null`).

---

## 10. Qué recibe Codex y qué entrega

**Recibe:** este `plan.md`; el [plan v4](../../plan-dsdd-visual.md) (§6, §7.2, §8, §10, §11, §12.6 F5, §12.8); [`F4/informe-implementacion.md`](../F4/informe-implementacion.md), [`F4/hallazgos-para-F5.md`](../F4/hallazgos-para-F5.md), [`docs/api.md`](../../api.md); `contract/schema.json` y `contract/examples/**`; el código de F4 (`src/dsdd_visual`, `tests`); [`fixtures/s1/`](../../../fixtures/s1/) y [`F0/evidencia/s1/`](../F0/evidencia/s1/) (procedimiento y límites de la CLI de Orca); `fixtures/build_fixture.py` y `fixtures/README.md`.

**Hace:** S0–S6 en orden (el modelo y sus pruebas primero); trabaja solo en DSDD-Visual dentro de R1 y en `/private/tmp/dsdd-visual-f5/`; aplica R1–R7; no pide permiso para trabajo reversible dentro de esos límites; ante ambigüedad devuelve `bloqueado` con la pregunta.

**Entrega** (en `DSDD-Visual/docs/fases/F5/`, más el código en la raíz del repo):
- `informe-implementacion.md`: resumen; pin y huella (manifiesto); ficheros creados/modificados; por paso S0–S6 comandos y resultados con enlace a evidencia; tabla F5-A1…A11 con `cumple / no cumple / no verificado / pendiente-usuario` y límites; desviaciones; casos nuevos T220+; lo pendiente de §9. **Sin «OK» ni validación independiente.**
- `hallazgos-para-F6.md`: forma final de la vista, constantes (`POLL_MS`…), qué se ha medido y qué no, discrepancias plan v4 ↔ contrato (D10) y defectos de F4/F2/F3 observados (con fichero y línea).
- `protocolo-manual.md`, `manifiesto-sha256.txt`, `evidencia/`.
- Código: `static/*`, `server.py`, `docs/api.md`, `README.md`/`CLAUDE.md`/`AGENTS.md`, `tests/**`, `scripts/browser_check.py`.

### Estructura de evidencia (solo lo que se crea)

```
DSDD-Visual/docs/fases/F5/
├── plan.md                      # este documento
├── informe-implementacion.md · hallazgos-para-F6.md · protocolo-manual.md
├── manifiesto-sha256.txt
└── evidencia/
    ├── entorno/{antes,despues,comparacion}.txt · base-g3.txt
    ├── g3/{run-1.txt,run-2.txt,run-3.txt,ids.txt,run-final.exit}
    ├── navegador/{mediciones.json,resumen.md,console.json,snapshot-a11y.json,screenshot-*.png}
    └── e2e/{resultado.txt,fingerprint-antes-despues.txt,dom-vs-api.json}
DSDD-Visual (nuevo o modificado): src/dsdd_visual/static/{index.html,app.css,model.js,render.js,status.js,favicon.svg}
  · src/dsdd_visual/server.py · docs/api.md · scripts/browser_check.py
  · tests/{test_server_static,test_static_safety,test_contrast,test_index_structure,test_view_cases,test_api_doc,test_model_js}.py
  · tests/js/model.test.js · tests/support/{view_cases,e2e_board}.py
```
