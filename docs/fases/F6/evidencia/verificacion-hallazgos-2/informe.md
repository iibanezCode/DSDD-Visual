# Segunda verificación independiente de los arreglos F.3, F.4 y F.5 — DSDD Visual

**Fecha:** 5 de diciembre de 2026.
**Repo verificado:** `/Users/igoribanez/Documents/Personal/DSDD-Visual`, `main` en `3f7e6ee`, con los arreglos **sin commitear** en el árbol de trabajo (12 ficheros modificados y `tests/test_cli.py` nuevo; `git diff` sin cambios respecto al estado recibido).
**Papel:** auditor independiente. No implementé estos arreglos; los compruebo con ejecuciones reales.

## Veredicto global

**CORRECTOS CON RESERVAS.**

Los tres defectos que señalé en la primera verificación están cerrados y se comportan como se pedía en ejecuciones reales:

- **F.3:** el informe del primer ciclo ya se pinta en la página (`#diagnostics` visible, `#report` con el markdown, «Copiar informe» operativo) y no aparece cuando `overall=ok`.
- **F.4:** un `--root` explícito sin `product.yaml` termina con código ≠ 0 y diagnóstico; un `--root` con `product.yaml` inválido mantiene el servicio vivo con backoff creciente; sin `--root` desde carpeta vacía y con varios candidatos termina con código 3.
- **F.5/C2:** una proposal antes legible y luego rota aparece en «Proposals con error» con su motivo, dispara el aviso «Hay proposals que no se pudieron leer.», el resumen pasa a `4 tareas · proposals ilegibles: 1` con `sprints de proposals ilegibles: desconocidos (1)`, las tareas previas siguen marcadas como dato anterior y, al reparar la proposal, todo vuelve a `ok` sin avisos ni datos anteriores.

Las reservas son menores y no bloquean los criterios del encargo: una **incoherencia informativa** en la zona «Resumen de sprints» (sigue mostrando el sprint conservado como actual mientras el resumen lo declara desconocido) y un **borde latente** de `last_complete_at` que solo se reproduce con un productor incoherente que el DSDD real no emite. Se detallan en el punto 6.

## Método y aislamiento

- Productos y estados **nuevos** en `/private/tmp/dsdd-visual-verif/v2` (`fixtures/{good,broken,seq,c1,multi-a,multi-b}`), generados con `fixtures/build_fixture_f6.py` mediante `gen_fixture_v2.py` (sustituye en memoria la raíz de scratch; no se editó el repositorio).
- `DSDD_ROOT=/Users/igoribanez/Documents/Personal/DSDD` en **solo lectura**. Todas las ejecuciones con `PYTHONDONTWRITEBYTECODE=1`, `UV_OFFLINE=1` y caché de `uv` ya caliente; sin red salvo `127.0.0.1`. Estados propios por caso.
- Navegador: solo pestañas propias creadas con `orca tab create --worktree folder:9f97826c-1723-454a-bcb6-34af1727c571`, cerradas en `finally`. `orca tab list` terminó con `tabs: []`.
- No se hizo `git add`, `commit` ni `push` en el repo verificado. Los únicos commits fueron dentro de los fixtures desechables (romper/reparar la proposal y el manifiesto).
- Todos los scripts de comprobación (`check_f3.py`, `check_f4.py`, `check_f5.py`, `check_side_effects.py`, `gen_fixture_v2.py`) y las evidencias viven en `docs/fases/F6/evidencia/verificacion-hallazgos-2/`.

## 1. F.3 — informe de diagnóstico en la página real — **PASA**

Comando: `python3 docs/fases/F6/evidencia/verificacion-hallazgos-2/check_f3.py` (visor real sobre `fixtures/broken`, `product.yaml` con `schema: 99`, y sobre `fixtures/good`).

| Comprobación | Resultado |
|---|---|
| API `/api/snapshot` con el manifiesto inválido | `overall=failed`, `report.kind=harness-failed`, `report.markdown` presente, `view=null` |
| `#diagnostics` | **visible** (`hidden=false`) con la píldora «Fallido» |
| `#report` | contiene `# Diagnóstico de DSDD Visual`, `## Comando`, carpeta, harness, comando y el error `expected standalone DSDD schema 1`; >200 caracteres |
| Botón «Copiar informe» | click de confianza sobre la pestaña propia → la página publica **«Informe copiado»** |
| Consola | 0 entradas de nivel `error` |
| Producto sano (`overall=ok`) | `#diagnostics.hidden=true` y `#report` vacío |

Observaciones honestas:

- El `<details id="diagnostics">` se sirve **plegado**; hay que abrirlo para leer el markdown. El contenido está íntegro en el DOM y la captura se tomó ya abierto. No es un defecto: el informe es visible y accesible con un click. Antes estaba directamente oculto.
- El agente no pudo leer el contenido del portapapeles con `orca clipboard read` (el daemon devolvió error de foco/disponibilidad, no del visor). La prueba del copiado es la **confirmación propia de la página**: `navigator.clipboard.writeText` resolvió y el `<span role="status">` pasó a «Informe copiado». El texto copiado es exactamente `#report.textContent`, que sí verificamos completo.

Evidencia: `f3-informe.json`, `f3-A-manifest-invalido.png` (informe abierto y «Informe copiado»), `f3-B-producto-sano.png`, `check_f3.py`.

## 2. F.4 — ámbito explícito y A2/A3 — **PASA**

Comando: `python3 docs/fases/F6/evidencia/verificacion-hallazgos-2/check_f4.py` (proceso real `python3 -c "from dsdd_visual.cli import main; raise SystemExit(main())"`, `--port 0`, `--interval 2`).

| Caso | Resultado |
|---|---|
| **A. `--root` inexistente** | **Termina con código 6** y diagnóstico en stderr: `runner-unavailable`, `[Errno 2] No such file or directory` |
| **B. `--root` existente sin `product.yaml`** | **Termina con código 2** y diagnóstico: `Missing …/product.yaml`, `exit_code 2` |
| **C. `--root` con `product.yaml` inválido (`schema: 99`)** | **Sigue vivo**, publica URL, `overall=failed`, `report=harness-failed` con markdown; backoff observado **2 → 4 → 8 → 16 s**; stderr: «El primer ciclo falló pero el producto está identificado: el servicio sigue y reintenta con espera.» |
| **D. Sin `--root` desde carpeta vacía** | **Termina con código 3** y diagnóstico: `Cannot discover a DSDD product`, `exit_code 3` |
| **E. Varios candidatos** (estado propio con dos productos) | **Termina con código 3** y diagnóstico: `Multiple products match`, con las dos rutas |

Los cinco casos y el backoff estrictamente creciente cumplen. La distinción A2/A3 ya no se pierde por la vía de un `--root` explícito.

Evidencia: `f4-arranque.json`, `check_f4.py`.

## 3. F.5 / C2 — proposal antes legible que se rompe y recuperación — **PASA**

Comando: `python3 docs/fases/F6/evidencia/verificacion-hallazgos-2/check_f5.py` (visor real sobre `fixtures/seq`, pestaña de Orca). Se rompe la proposal fijando `base: develop` en `propose/alpha/propose.yaml` y se repara restaurando la base fijada.

| Momento | Resumen / API |
|---|---|
| Antes | `4 tareas`, zona de proposals vacía, `overall=ok`, `last_complete_at` fijado |
| Rota | `overall=partial`; proposal `status=error`, `stale=true`; 4 tareas `stale`; avisos `stale-units` + `unreadable-proposals`; resumen **`4 tareas · proposals ilegibles: 1`** y **`sprints de proposals ilegibles: desconocidos (1)`**; `last_complete_at` **no avanza** |
| Recuperada | `overall=ok`; proposal `status=ok`, `stale=false`, **sin clave `error`**; 0 tareas `stale`; sin avisos; resumen vuelve a `4 tareas` sin sufijos; `last_complete_at` avanza |

En la página, con la proposal rota:

- Zona **«Proposals con error · ?»** con 1 ítem `alpha · alpha proposal`, cuerpo `Proposal ilegible` + `Proposal reads an unpinned revision: Unpinned ref: develop` + `proposal/alpha` + `Dato anterior`.
- Banners: **«Hay datos anteriores conservados.»** y **«Hay proposals que no se pudieron leer.»**.
- Tarjetas: 4 con `card--stale` («Dato anterior · hace 3 s»).
- Cabeceras con cuenta (`Pendiente · 4`, etc.), no `?`.

Tras reparar: zona «Proposals con error · 0» sin ítems, banners desaparecidos, píldora «Correcto», tarjetas sin «Dato anterior», resumen y `last_complete_at` actualizados.

Evidencia: `f5-c2-c1.json`, `f5-c2-antes.png`, `f5-c2-rota.png`, `f5-c2-recuperada.png`, `check_f5.py`.

## 4. C1 — proposal ilegible desde el principio — **PASA (sin cambios)**

Comando: el mismo `check_f5.py`, escenario C1 sobre `fixtures/c1` (proposal ya rota antes de arrancar).

- Zona «Proposals con error · ?» con el ítem `alpha` y su motivo.
- Resumen **«Tareas desconocidas · Avisos, bloqueos y estados desconocidos · …»**.
- Cabeceras del tablero terminadas en `· ?`.
- Aviso **«Hay proposals que no se pudieron leer.»** y **no** «Hay datos anteriores conservados.».
- API: `overall=partial`, `notices=[unreadable-proposals]`, proposal `status=error`, **`stale=false`**, `last_complete_at=null`.

Evidencia: `f5-c2-c1.json`, `f5-c1-sin-datos.png`.

## 5. Regresión — **PASA**

| Ejecución | Comando | Resultado |
|---|---|---|
| Suite | `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests` | **Ran 45 tests, OK** (3,86 s) |
| Contrato | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/sync_contract.py --check` | **`35 pinned files match e8cb909…`**, código 0 |
| Navegador hostil | `scripts/browser_check_f6b.py --scenario hostil-completo --repeat 1` | **PASA**, 16 comprobaciones |
| Navegador E23 | `… --scenario e23-dom --repeat 1` | **PASA**, 13 comprobaciones |
| Navegador a11y | `… --scenario a11y --repeat 1` | **PASA**, 30 comprobaciones |
| Navegador general | `scripts/browser_check.py --repeat 1` | código 0; `console.entries=[]`; capturas 600/900/1400 |

Evidencia: `a-suite.txt`, `a-sync-contract.txt`, `e-hostil.log`, `e-e23.log`, `e-a11y.log`, `e-browser.log` y sus carpetas con `mediciones.json` y capturas.

## 6. Efectos colaterales nuevos — **sin defecto bloqueante; 2 observaciones**

Comando: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 docs/fases/F6/evidencia/verificacion-hallazgos-2/check_side_effects.py` (merge de secuencias reales, ciclo con runner en memoria, aislamiento entre proposals y `model.js` en Node).

Lo comprobado y correcto:

- **`complete` / `last_complete_at`:** con la proposal rota, el merge **no** avanza `last_complete_at` (se conserva el de la última lectura completa) y `complete` es falso por las filas `stale` y por el componente `proposals=error`. Al recuperar, `last_complete_at` avanza y no queda ningún `stale`.
- **Recuperación en ciclos siguientes:** secuencia sano → roto → sano en `Cycle`: `ok` → `partial` (con `stale-units` + `unreadable-proposals`) → `ok` con avisos vacíos, `error` eliminado de la proposal, tareas frescas y sin diagnóstico residual.
- **`stale`:** al romperse una proposal solo envejecen **sus** tareas; en una prueba con dos proposals (`alpha` rota, `beta` sana) las 4 tareas de `beta` siguen frescas y `last_complete_at` se conserva.
- **Otros consumidores de `proposals[].status`:** solo `cycle.py` (aviso y `partial`) y `model.js` (zona, tareas desconocidas, sufijos). `render.js`, `status.js` y la validación del contrato no leen ese campo semánticamente.

**OBS-1 (menor, reproducida en la página real):** con la proposal rota, la zona **«Resumen de sprints · 1»** sigue mostrando el sprint conservado y **sin marca de «Dato anterior»**, mientras el resumen dice `Sprints listos: 0, no listos: 1, … · sprints de proposals ilegibles: desconocidos (1)`. Es decir, el mismo sprint se cuenta como conocido en la zona y como desconocido en el resumen. No incumple el texto del encargo (que exige el sufijo de desconocidos), pero es una incoherencia informativa introducida al reconocer la proposal como ilegible sin tocar la zona de sprints. Evidencia: `f5-c2-rota.png` y `f6-efectos-colaterales.json` (`observations.sprints_zone_after_break`).

**OBS-2 (latente, no reproducible con el DSDD real):** si un productor emitiera `proposals[].status='error'` pero marcara `components.proposals.status='ok'` (incoherente; el DSDD real marca el componente `error`), la fila fresca queda `stale=false` y `merge` podría fijar `last_complete_at` en un ciclo incompleto. Antes del arreglo la fila fresca era `stale=true` y eso lo impedía. Caso mínimo reproducible en `f6-efectos-colaterales.json` (`latent_inconsistent_component`: `complete_recorded=true`). No es un fallo del DSDD actual; queda como nota por si el contrato algún día no garantiza la coherencia componente/fila.

**Reserva preexistente (F.6, no tocada):** `scope_failure` sigue dependiendo de los dos mensajes literales de descubrimiento (`Cannot discover a DSDD product`, `Multiple products match`). Un cambio de redacción de DSDD convertiría un fallo de descubrimiento en «servicio vivo sin producto». No se ha encontrado un caso real distinto en este pin.

## Lo que no se pudo verificar

- **Contenido literal del portapapeles** tras «Copiar informe»: el agente no pudo leerlo con Orca (error de foco/daemon). Sí se verificó que la página confirma el copiado y que `#report` contiene el markdown completo.
- **Errores de descubrimiento distintos** de los dos mensajes actuales de DSDD: no existen en este pin; la reserva de acoplamiento de F.6 sigue abierta.
- **`--root` con manifiesto ilegible por algo distinto de `schema: 99`** y de la ausencia de `product.yaml`: solo se probaron esos dos casos.
- **Findings de una proposal que se rompe en la página real:** el fixture no tiene findings; el camino de `findings_status='error'` solo se revisó en código y en las pruebas de la suite, no end-to-end.
- **Aislamiento entre proposals en la página real:** el fixture tiene una sola proposal; el aislamiento se verificó a nivel de `merge` con una snapshot sintética de dos proposals.

## Conclusión

Los tres defectos de mi informe anterior quedan **cerrados y verificados con ejecuciones reales**: informe visible en página (F.3), terminación correcta de `--root` inválido (F.4) y proposal conservada visible con aviso, motivo, recuento y recuperación limpia (F.5/C2). C1 no ha cambiado y la regresión (45 pruebas, pin de contrato y navegador) está en verde.

No hay defectos nuevos que impidan dar por buenos los arreglos. Quedan dos reservas menores —la incoherencia de la zona «Resumen de sprints» con el sprint conservado y el borde latente de `last_complete_at` ante un productor incoherente— y la fragilidad preexistente de F.6. Veredicto: **CORRECTOS CON RESERVAS**.
