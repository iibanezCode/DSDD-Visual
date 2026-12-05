# Verificación independiente de los arreglos de la auditoría — DSDD Visual

**Fecha:** 5 de diciembre de 2026.
**Repo verificado:** `/Users/igoribanez/Documents/Personal/DSDD-Visual`, `main` en `3f7e6ee`, con los arreglos **sin commitear** en el árbol de trabajo (12 ficheros modificados y `tests/test_cli.py` nuevo).
**Papel:** auditor independiente que comprueba los arreglos; no los implementé y no los doy por buenos sin ejecución real.

## Veredicto global

**CORRECTOS CON RESERVAS.**

Los cinco arreglos principales se comportan como se espera en ejecuciones reales: H-02 (el servicio sobrevive a un fallo del primer ciclo y reintenta con backoff creciente), H-01/F6-H-01 en el caso de proposal nunca leída (zona de error, «Tareas desconocidas», cabeceras «?», aviso correcto), M-05 (formas elementales rechazadas con `contract-invalid`) y M-07 (`sync_contract.py --check` pasa con el pin declarado `e8cb909…`). La suite actual y la regresión de navegador están en verde.

Ahora bien, la búsqueda de efectos colaterales ha encontrado **dos defectos reales** que impiden calificar los arreglos como completos:

1. **El informe del primer ciclo no es visible en la página.** El payload servido sí contiene `report` con `markdown`, pero `buildBoard` sale por la rama `!view` sin incluir `report`; el `<details>` de diagnóstico queda oculto y vacío. La página dice «consulta el informe» y no hay informe. Repro: producto con `product.yaml` inválido; API con `report.kind=harness-failed`, DOM con `#diagnostics.hidden=true` y `#report` vacío.
2. **`--root` inválido deja el servicio vivo para siempre.** `scope_failure` solo reconoce los mensajes de descubrimiento sin `--root`; con `--root /carpeta/sin/product.yaml` el servicio arranca, dice «el producto está identificado» y se queda reintentando sin producto. Es una regresión de A2 por la vía explícita.

Además hay dos huecos de H-01 que la verificación deja a la vista (no bloquean los criterios literales del encargo, pero contradicen el espíritu «null ≠ vacío»): una proposal **antes legible** y luego rota desaparece de la zona «Proposals con error» y del aviso «Hay proposals que no se pudieron leer» (queda como dato anterior), y los **sprints** de una proposal ilegible se siguen contando como `0` en vez de desconocidos.

## Método y aislamiento

- Todo producto, fixture y estado se creó bajo `/private/tmp/dsdd-visual-verif/`. Nunca se leyó ni escribió `~/.local/state/dsdd` ni un producto real.
- `DSDD_ROOT=/Users/igoribanez/Documents/Personal/DSDD` en solo lectura (`e8cb909`). Todas las ejecuciones del visor usaron `PYTHONDONTWRITEBYTECODE=1`, `UV_OFFLINE=1` y una caché de `uv` ya caliente (`/private/tmp/dsdd-visual-f6/uv-cache`); sin red salvo `127.0.0.1`.
- El generador `fixtures/build_fixture_f6.py` impone su raíz de scratch `/private/tmp/dsdd-visual-f6`. Para respetar el aislamiento exigido sin editar el repositorio, `gen_fixture.py` (evidencia) executa el mismo código sustituyendo **en memoria** esa raíz por `/private/tmp/dsdd-visual-verif`. Los productos resultantes viven en `verif/fixtures/*`.
- El árbol sin arreglos se obtuvo con `git archive HEAD | tar -x` en `/private/tmp/dsdd-visual-verif/orig` (sin `git stash`), copiando encima solo las pruebas nuevas.
- Navegador: solo pestañas propias con el CLI de Orca (`tab create --worktree folder:9f97826c-1723-454a-bcb6-34af1727c571`), cerradas en `finally`. `orca tab list` terminó sin pestañas nuestras abiertas.
- No se hizo `git add`, `commit` ni `push` en el repo verificado. Los únicos commits fueron dentro de los fixtures desechables (para romper a propósito un manifiesto o una proposal).

## A. Suites y pin del contrato — **PASA**

Comandos y resultados:

| Ejecución | Comando | Resultado |
|---|---|---|
| Árbol con arreglos | `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests` | **43 pruebas, OK** (3,35 s) |
| Pin | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/sync_contract.py --check` | **`35 pinned files match e8cb909…`, código 0** |
| Árbol sin arreglos + pruebas nuevas | mismas pruebas en `verif/orig` | `Ran 43 tests`, **FAILED (failures=6, errors=1)** |
| Pin en árbol sin arreglos | `scripts/sync_contract.py --check` en `verif/orig` | `mismatch: compat/dsdd.json`, código 1 |

Pruebas nuevas que fallan sin los arreglos (y pasan con ellos): `test_cli.ScopeFailureTests.test_only_discovery_failures_end_the_process` (error), `test_cli.FirstCycleTests.test_identified_product_failure_keeps_service_and_retries`, `test_contract_merge…test_list_elements_are_validated` (blockers, operations, phase_findings), `test_cycle…test_unreadable_proposal_is_partial_and_not_reported_as_kept_data` y `test_model_js…test_model_in_node` (los 3 casos JS nuevos de H-01/F6-H-01 fallan: no existe la zona `proposals`, `columns` no lleva `count:null`).

Evidencia: `a-suite-actual.txt`, `a-suite-orig.txt`, `a-sync-contract.txt` y `a-sync-contract-orig.txt` (árbol sin arreglos: `mismatch`, código 1).

## B. H-02: arranque real — **PASA**

Se lanzó el proceso real `python3 -c "from dsdd_visual.cli import main; raise SystemExit(main())"` con `PYTHONPATH=src`, `--port 0`, `--interval 2`, cwd dentro del fixture.

| Caso | Resultado |
|---|---|
| **B1. Producto identificado con `product.yaml` con `schema: 99`** (commit en el fixture) | El proceso **publicó URL y siguió vivo**; `/api/snapshot` devolvió `overall=failed`, `report.kind=harness-failed` con markdown y `backoff_s>0`. Se observaron 4 ciclos con backoff **2 → 4 → 8 → 16 s**. stderr: «El primer ciclo falló pero el producto está identificado: el servicio sigue y reintenta con espera.» |
| **B2. Carpeta vacía sin producto** | Terminó con **código 3** y el informe de diagnóstico en stderr (A2). |
| **B3. Varios candidatos** (dos productos registrados en un estado propio) | Terminó con **código 3**, mensaje `Multiple products match` y informe (A2). |

Evidencia: `b-arranque.json`; reproductor `check_b_startup.py`.

## C. H-01 y F6-H-01 en la página real — **PASA (con reservas)**

Se rompió una proposal fijando `base: develop` (rama no fijada) en `propose/alpha/propose.yaml`, lo que `snapshot` aísla como `proposal-unreadable`. Dos escenarios con visor real y pestaña de Orca:

**C1 — proposal ilegible desde el primer arranque (sin datos anteriores):**

- Zona **«Proposals con error · ?»** con el ítem `alpha · proposal ilegible` y el motivo `Proposal reads an unpinned revision: Unpinned ref: develop` / `proposal/alpha`. La zona aparece plegada por defecto (solo «Requiere atención» se abre sola), pero el ítem y su motivo están en el DOM.
- Resumen: **«Tareas desconocidas · Avisos, bloqueos y estados desconocidos · …»** (no «0 tareas»).
- Las 7 cabeceras del tablero: `Pendiente · ?`, `Planificando · ?`, …, `Cancelada · ?`.
- Avisos: **«Hay proposals que no se pudieron leer.»** y **no** aparece «Hay datos anteriores conservados.» (nunca los hubo).
- API: `overall=partial`, `notices=[unreadable-proposals]`, proposal `status=error`, **`stale=false`**.
- Captura: `c-C1-sin-datos-previos-antes.png`.

**C2 — vista previa buena y luego la proposal rota:**

- Antes: `4 tareas`, zona de proposals vacía, `overall=ok`.
- Después: se conservan las **4 tareas marcadas como dato anterior** (`card--stale`, API con `stale_tasks=4`), proposal `stale=true`, `overall=partial` con aviso **«Hay datos anteriores conservados.»**; las cabeceras siguen contando (`Pendiente · 4`, resto `0`), no `?`.
- Capturas: `c-C2-vista-previa-antes.png`, `c-C2-vista-previa-despues.png`.

**Reservas encontradas en C2** (no incumplen el texto literal del encargo, pero sí el objetivo de H-01): en el caso con datos previos la proposal conserva `status="ok"` (con `error` adjunto), por lo que la zona «Proposals con error» queda con **0 ítems** (solo `· ?`) y **no** se emite el aviso «Hay proposals que no se pudieron leer»; el motivo del fallo no es visible en la página. El resumen se queda en `4 tareas` y **no** llega a la forma `N tareas · proposals ilegibles: 1` que el encargo admite cuando hay tareas legibles, porque el filtro es por `status==='error'`. Además, con la proposal ilegible el resumen sigue diciendo **«Sprints listos: 0, no listos: 0, desconocidos: 0»**, es decir, cuenta los sprints desconocidos como cero.

Evidencia: `c-pagina.json` (incluye `observations`), reproductor `check_c_page.py`, capturas citadas.

## D. M-05: validación de formas elementales — **PASA**

Con `contract.validate` sobre `valid/implicit.json` mutado:

| Mutación | Resultado |
|---|---|
| `tasks[i].blockers = [null]` | `contract-invalid` |
| `tasks[i].operations = [3]` | `contract-invalid` |
| `tasks[i].phase_findings = [{}]` | `contract-invalid` |

Los 4 ejemplos `valid/*` y los 5 `partial/*` siguen aceptándose. Con una snapshot **servida por el servidor real** (ciclo con runner que devuelve `blockers:[null]`): `overall=failed`, `view=null`, `report.kind=contract-invalid`, `last_cycle.error_code=contract-invalid` y markdown presente.

Evidencia: `d-contrato.json`, reproductor `check_d_contract.py`.

## E. Regresión de navegador — **PASA**

| Escenario | Resultado |
|---|---|
| `scripts/browser_check_f6b.py --scenario hostil-completo --repeat 1` | **PASA**, 16 comprobaciones, 0 fallos |
| `… --scenario e23-dom --repeat 1` | **PASA**, 13 comprobaciones, 0 fallos |
| `… --scenario a11y --repeat 1` | **PASA**, 30 comprobaciones, 0 fallos |
| `scripts/browser_check.py --repeat 1` | **código 0**, sin `error.txt`, 0 entradas de consola de nivel `error` |

Evidencia: `e-hostil/`, `e-e23/`, `e-a11y/`, `e-browser/` (con `mediciones.json` y capturas) y sus `.log`.

## F. Efectos colaterales — **FALLA (dos defectos) + dos reservas**

### F.1 `merge.py`: `stale=False` en proposal nunca leída — correcto en los caminos probados

- `merge(None, partial/proposal)` → proposal `stale=false`, 0 tareas.
- `merge(anterior, partial/proposal)` → proposal `stale=true`, y en el escenario real C2 las 4 tareas quedan `stale`.
- `merge(None, valid/implicit)` → `last_complete_at` fijado, sin ningún `stale`.
- La suite de fusión/ciclo sigue en verde (A).

Evidencia: `f-efectos-colaterales.json`.

### F.2 `count:null` y columnas «Otros» — correcto

En una página real se sustituyó `buildBoard` por un modelo con dos columnas `count:null` (una de ellas «Otros (estado desconocido)») y se ejecutó `DsddRender.render`: cabeceras `Pendiente · ?` y `Otros (estado desconocido) · ?`, sin errores JS ni de consola. Con tareas conocidas, la columna «Otros» sigue mostrando su cuenta entera. Evidencia: `f-count-null.json`, `f-count-null.png`, `check_f_count_null.py`.

### F.3 Defecto — el informe del primer ciclo no se pinta

Reproducción real: fixture con `product.yaml` inválido, visor real, pestaña de Orca.

- API `/api/snapshot`: `overall=failed`, `report.kind=harness-failed`, `report.markdown` presente, `view=null`.
- DOM: píldora **«Fallido»**, avisos «DSDD terminó con error; consulta el informe» y «Fallo persistente…», pero **`#diagnostics.hidden=true` y `#report` vacío**. La página nunca muestra el informe.
- Causa localizada: `model.js` `buildBoard` retorna en la rama `if (!view) return {status,empty:true,columns:[],lanes:[],zones:[],summary:…,banners:[]}` **sin la clave `report`**. `render.js` oculta el diagnóstico cuando `!model.report`.
- Mínimo con Node: `buildBoard({status:{overall:'failed'},view:null,report:{markdown:'x'}},0)` devuelve un objeto **sin** `report` (`f-repro-informe.txt`).

Esto deja incompleto el objetivo de A3 que H-02 decía cubrir: el servicio sigue vivo, pero el diagnóstico solo existe en stderr y en la API, no en la página. Evidencia: `f-informe.json`, `f-informe-primer-fallo.png`, `f-repro-informe.txt`.

### F.4 Defecto — `--root` inválido no termina (falso «producto identificado»)

Reproducción: visor con `--root /private/tmp/dsdd-visual-verif/root-vacia` (carpeta existente sin `product.yaml`). El proceso **publica URL y sigue vivo**; stderr dice «El primer ciclo falló pero el producto está identificado: el servicio sigue y reintenta» y la API devuelve `overall=failed`, `report=harness-failed`, `view=null`. DSDD respondió `Missing …/product.yaml` con `exit_code 2`.

`scope_failure` solo considera A2 si el stdout contiene exactamente `Cannot discover a DSDD product` o `Multiple products match`; un ámbito explícito inválido (error de usuario) no coincide y se trata como A3. Antes del arreglo el proceso terminaba con código ≠ 0. Evidencia: `f-root-invalida.txt`.

### F.5 Reserva — proposal antes legible y luego rota

Ya descrita en C2: el estado fusionado conserva la proposal con `status="ok"` y `stale=true` (más `error`), de modo que `unreadable = proposals.filter(p => p.status === 'error')` queda vacío: no hay ítem en la zona, ni aviso `unreadable-proposals`, ni motivo visible. La información viaja en el payload (`error` presente), pero la página no la muestra. Los sprints de esa proposal también se presentan como `0`.

### F.6 Reserva menor — detección de A2 por subcadena

`scope_failure` depende de dos mensajes de texto del harness. Cualquier cambio de redacción de DSDD convertiría un fallo de descubrimiento en «servicio vivo sin producto» (y, por F.3, sin informe visible). No se ha encontrado un caso real distinto de los dos mensajes actuales, pero el acoplamiento es frágil.

## Lo que no se pudo verificar

- Semántica de A2 para errores de descubrimiento distintos de los dos mensajes actuales de DSDD (no existen en este pin).
- Comportamiento de `--root` apuntando a un producto cuyo manifiesto es ilegible pero **no** por esquema (solo se probó `schema: 99` y carpeta sin manifiesto).
- Instalación fría con red y caché de `uv` vacía: se usó una caché caliente y `UV_OFFLINE=1`, como exige el aislamiento sin red.
- Rendimiento (A17) y revisión visual manual de todas las anchuras: fuera del encargo de esta verificación.

## Conclusión

Los arreglos de H-01 (caso sin datos previos), H-02 (supervivencia y backoff), M-05 y M-07 son **correctos y están cubiertos por pruebas que fallan sin ellos**. La regresión de navegador no se rompe.

No obstante, no pueden darse por cerrados: un fallo del primer ciclo deja el servicio vivo **sin informe visible en la página** (F.3), y un `--root` inválido ya no termina (F.4), justo el límite que A2/A3 exigen distinguir. A ello se suman dos huecos de H-01 en el caso «antes legible, luego roto» y en el recuento de sprints. Veredicto: **CORRECTOS CON RESERVAS**.
