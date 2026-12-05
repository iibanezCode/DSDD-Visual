# F0 · Auditoría independiente (OpenCode)

**Fecha:** 2026-12-05
**Fase:** F0 — preparación (sin cambios en DSDD)
**Implementador:** Codex
**Auditor:** OpenCode (DevExpert Chat), sesión separada
**Base auditada:** DSDD `8b2a58b5ae3cf92352866833d7c455b54770070e` (árbol `b39921a80c55faa5c86a3ffc271555bdcdef9478`)
**Ancla de validación:** `docs/fases/F0/evidencia/manifiesto-sha256.txt`, 226 entradas, SHA-256 del propio manifiesto `3df362a617b1050dfb891e115b45770c95f77f18bdbb7d44654ef0831caf9025`
**Scratch de auditoría:** `/private/tmp/dsdd-visual-f0-val/` (fixtures, G1, sondas y capturas propias)

---

## 1. Veredicto

**OK técnico de F0**, con desviaciones declaradas de severidad baja/info que no invalidan ningún criterio y que se trasladan a F1. No hay hallazgos críticos ni altos abiertos.

Los nueve criterios F0-A1…F0-A9 se cumplen con evidencia reproducible. Las dos únicas salvedades funcionales son:

- La línea base G1 se ejecutó en un **clon independiente + worktree detached vinculada al clon**, no en una worktree registrada en el `.git` de DSDD ni en la ruta literal del plan. El contenido (HEAD, árbol, limpieza, import de `dsdd`) es equivalente y está declarado; ver F0-V1-01.
- El repositorio del visor contiene un `.DS_Store` preexistente (no creado por F0) además de `docs/` y `fixtures/`; está preservado y documentado; ver F0-V1-03.

Quedan como **PENDIENTE-USUARIO**, fuera del OK técnico y bloqueantes solo para F5: el protocolo manual de S1 y un producto DSDD real para el caso real de S4.

---

## 2. Método

1. Lectura del plan y del código/artefactos **antes** del informe del implementador; contraste posterior con `informe-implementacion.md` y `informe-implementacion-anterior.md`.
2. Verificación del manifiesto (`shasum -a 256 -c`) al empezar y al terminar.
3. Huellas propias del entorno (DSDD principal, DSDD-2, ramas, worktrees, estado real, caché, recursos de suite, visor) antes y después, con el mismo método.
4. Reejecución en scratch propio, sin tocar DSDD, el estado real ni la evidencia de Codex:
   - G1 una vez en la worktree vinculada (`baseline-linked`).
   - Generador `e19` dos veces + normalización + `diff` + conteo independiente + rechazo de rutas.
   - S4 completo, S5 hasta el bloqueo de cierre, S6 C1 y C4, uv (frío + 5+5 calientes) y S1 para 600/900/1400.
5. Comparación con los datos crudos y resúmenes del implementador; las diferencias se declaran con margen.

Entorno: macOS, Apple M3 Pro (12 CPU lógicas), Python 3.15.2, PyYAML 6.0.3, Orca 1.4.290. Todas las ejecuciones con `PYTHONDONTWRITEBYTECODE=1`, `DSDD_STATE_DIR`/`DSDD_HOOK_STATE`/`TMPDIR` aislados y `--state-dir` explícito.

---

## 3. Manifiesto y preservación

- **Manifiesto:** 226/226 entradas correctas antes y después. Cubre todo `fixtures/` y `docs/fases/F0/` salvo el propio manifiesto. Sin ficheros ausentes ni adicionales atribuibles al implementador.
- **DSDD principal:** `HEAD` sin cambios; `git status` con las mismas dos entradas ajenas (`?? docs/data-model-consolidation-plan.md`, `?? dsdd/`); hash de ramas y worktrees idéntico; **ninguna worktree ni rama nueva**.
- **DSDD-2:** estado y los tres ficheros de trabajo idénticos antes/después.
- **Estado real (`~/.local/state/dsdd`, 12 ficheros) y caché (`~/.cache/dsdd`, 1 fichero):** huellas idénticas (método `hash+tamaño+mtime`). No se escribió estado real.
- **Visor:** mismo conjunto de 266 rutas sin seguimiento **antes de escribir este informe**; solo `.DS_Store` queda fuera de `docs/`/`fixtures/`; sin commits (el repo no tiene ninguno). La única alta posterior es este propio informe, que el manifiesto no cubre por ser del validador.
- **Producto real registrado** (`state/products.json` → `Personal/FitOS/repos/fitos-docs`): no se ejecutó ninguna orden contra él; comprobación indirecta: 0 ficheros con `mtime` posterior al inicio de F0 y `products.json` sin cambios. Sus 5 cambios locales (`AGENTS.md`, `README.md`, `docs/dsdd.md` y dos skills) son previos y ajenos.
- **Efectos fuera de repos:** `/tmp/dsdd-suite-resources-<uid>` pasó de 574 a 617 entradas por mis reejecuciones (el implementador documentó 363→469 y 469→574). Se conserva; no se borra nada ajeno.
- **Efecto del validador en scratch:** una `__pycache__` creada por mi comprobación de import en `baseline-linked/src/dsdd` fue eliminada; está ignorada por Git y el árbol quedó limpio (`status` vacío, `HEAD` = `BASE_SHA`).

Mi comparación reproduce la del implementador (`entorno/comparacion.txt` y `continuacion-comparacion.txt`): todas las huellas `IGUAL` salvo el crecimiento esperado de recursos temporales.

---

## 4. Criterios

| ID | Resultado | Comprobación propia | Evidencia |
|---|---|---|---|
| **F0-A1** | **Cumple** (equivalencia funcional; desviación F0-V1-01) | G1 ejecutada una vez por mí en `baseline-linked`: `Ran 158 tests in 462.677s`, `OK`, exit 0, conjunto de IDs fallidos vacío = conjunto del implementador. `import dsdd` → `/private/tmp/dsdd-visual-f0/baseline-linked/src/dsdd/__init__.py`. Evidencia: 4 ejecuciones (clon 468.741/555.027 s; worktree 541.365/485.912 s), todas 158/158 `OK`, exit 0, sin intermitentes. | `evidencia/baseline/{g1-run1,g1-run2,linked-run1,linked-run2}.txt`, `.exit`, `resumen.json`, `resumen-continuacion.json`; logs propios `logs/g1-run1.txt`, `logs/g1-run1.exit` |
| **F0-A2** | **Cumple** | Dos `e19` reconstruidos por mí (101,33 s cada uno), normalizados y comparados: `diff` vacío (24 113 bytes cada uno), **byte-idénticos** también al normalizado de la evidencia `e19-h`. Rechazo verificado con salida exit 2 y nada creado para `/private/tmp/forbidden-f0-out` y para `DSDD/f0-forbidden-out`. | `evidencia/generador/diff-normalizado*.txt`, `rechazo-ruta*.txt`; logs propios `logs/e19v{1,2}*`, `logs/rechazo-main.txt` |
| **F0-A3** | **Cumple** | Conteo independiente sobre el JSON: 2 proposals, 40 tasks, `pending` 33, `implementing` 3, `integrated` 1, `implemented` 1, `planned` 1, `cancelled` 1; hallazgo bloqueante `T07`/`phase=finish` sobre task `implementing`; 10 `pending` bloqueadas por dependencia; `alpha` con sprints explícitos `sprint-1`/`sprint-2` (10 tasks cada uno, repos `client`+`server`) y `beta` implícito (20). Los dos fixtures propios dan el mismo resultado y `verify_fixture.py` sale 0 con las 11 comprobaciones verdaderas. Límites y combinaciones no probadas en `limites.md`, como exige el criterio. | `evidencia/generador/e19-{h,i}-status.json`, `e19-h-verificacion.json`, `limites.md`; logs propios `logs/e19v{1,2}-status.json`, `-verif.json` |
| **F0-A4** | **Cumple** | **S4** reproducido completo (a, b, c, d, e, f, g, h ± `--root`, symlinks, `DSDD_ROOT`): productos detectados en a/b/c/e, exit 3 y textos exactos `Cannot discover a DSDD product. Use --root or run setup.` (d, g) y `Multiple products match. Select --root: …` (f); h usa el manifiesto del árbol cuando falta en HEAD. **S5** reproducido hasta el cierre: bloqueos `Delivery selection requires explicit confirmation before publication` y `Delivery closure requires explicit confirmation of the presented results`, exit 3, registro de operación `state=blocked` con `args` y `status.operations` coherentes. **S6** C1 y C4 reejecutados; ver §5. **S7** con veredicto explícito `NO VERIFICADO` y criterio de inyectividad/determinismo; no se presenta la asociación como fiable. | `evidencia/s4/`, `s5/`, `s6/`, `s7/`; logs propios `logs/s4-*.json`, `logs/s5.json`, `logs/s6-*.jsonl` |
| **F0-A5** | **Cumple** | Con caché propio vacío: `--offline` falla (exit 1) con `No solution found when resolving script dependencies … pyyaml was not found in the cache and you require pyyaml==6.0.3`; con red calienta en 5,33 s; 5 `--offline` en caliente mediana 0,127 s (rango 0,125–0,132) y 5 sin `--offline` mediana 0,128 s (0,125–0,130). Sin `__pycache__` en la worktree ni en el clon. | `evidencia/uv/`, `uv/pycache.txt`; logs propios `logs/uv.json` |
| **F0-A6** | **Cumple** (manual PENDIENTE-USUARIO) | Repetida la secuencia completa en pestaña propia (puerto 18744, cerrada al final). Para 600/900/1400: `scrollWidth 1600 > clientWidth`, `scrollHeight 1191 > clientHeight 800`, `scrollLeft` 400/400/200, `scrollTop` 391, cabecera `top=0` y primera columna `left=0` respecto al contenedor tras desplazar, `documentScrollWidth` = `innerWidth`, consola sin entradas. `orca scroll --direction right` falla (`--direction must be "up" or "down"`), `scroll down` no mueve el contenedor; se usó `scrollBy` por `eval`, como documenta el informe. Capturas propias guardadas. | `evidencia/s1/informe.md`, `mediciones.json`, `screenshot-*.png`, `protocolo-manual.md`; `private/tmp/dsdd-visual-f0-val/s1/` |
| **F0-A7** | **Cumple con salvedad** (F0-V1-03) | Sin cambios versionados en DSDD ni DSDD-2; ninguna rama/commit/worktree nueva en DSDD; estado y caché reales intactos. El visor solo añade `docs/` y `fixtures/`; `.DS_Store` es previo (mtime 00:26, anterior al inicio de F0) y se preservó. | `evidencia/entorno/antes.txt`, `despues.txt`, `comparacion.txt`, `continuacion-*`, `visor-status.txt`; huellas propias |
| **F0-A8** | **Cumple** | Estado real y caché con la misma huella antes/después; efectos externos registrados (worktree/clon en scratch, crecimiento de recursos de suite, pestaña de Orca abierta y cerrada). Reconfirmado con mis propias huellas. | `evidencia/entorno/comparacion.txt`, `continuacion-comparacion.txt`; `logs/antes*`, `logs/despues.txt` |
| **F0-A9** | **Cumple** | Manifiesto 226/226 correcto antes y después; `hallazgos-para-F1.md` e `informe-implementacion.md` presentes y coherentes con la evidencia; el contenido de cada entregable coincide con su hash. | `manifiesto-sha256.txt`, `hallazgos-para-F1.md`, `informe-implementacion.md` |

---

## 5. S6 · reejecución

La evidencia cruda del implementador está completa y es coherente con sus resúmenes:

| Caso | Intentos | Clasificación | Comentario |
|---|---:|---|---|
| C1 (fresh, 179 llamadas) | 179 | 33 `idéntico-después`, 146 `idéntico-antes` | La rama de integración avanza con el checkout en `barrier-checkout`; no hay `mixto`. |
| C2 (plan) | 166 | 29 después, 137 antes | — |
| C3 (ref sintético) | 179 | 29 después, 150 antes | Marcado como sintético. |
| C4 (operación sintética) | 166 | 105 después, 26 antes, **35 `error`** | Error determinista al truncar el JSON de operación: `Invalid local state … Expecting value: line 1 column 7 (char 6)`, exit 2. Debe pasar a F3. |
| C5 (`finding` real) | 179 | 29 después, 125 `mixto`, 25 antes | Mezcla real de antes/después. |
| C6 (proceso retrasado) | 50 | 50 `idéntico-después` | Retrasos 0,009–0,494 s. |

**Reejecución propia:** C1 y C4 completos (179/179 y 166/166 barreras), sobre fixtures reconstruidos desde cero; resultados y comparación en §5.1. El arnés restaura el fixture por intento y dispara una única mutación en la llamada `k`; la clasificación se calcula sobre `status` normalizado. Es el mismo procedimiento del plan y del código de `fixtures/probe_fresh_harness.py`.

### 5.1 Resultado final de mi reejecución

Ambos barridos se hicieron sobre fixtures **reconstruidos desde cero**. Un primer intento se descartó porque, al abortar un barrido anterior, el fixture conservaba el fichero de operación sintético y la variante `create` de C4 quedaba enmascarada; no afectó a la evidencia del implementador y no se usa en esta auditoría.

- **C1:** 179/179 barreras, exit 0. **33 `idéntico-después`, 146 `idéntico-antes`, 0 `mixto`, 0 `error`**; la transición después→antes ocurre en la barrera 34. Idéntico al crudo del implementador.
- **C4:** 166/166 barreras, exit 0. **105 `idéntico-después`, 26 `idéntico-antes`, 35 `error`**. Por variante: `create` 35/7, `replace` 35/7, `truncate` 0/6 + 35 errores, `delete` 35/6. Los 35 errores son exit 2 con `Invalid local state … Expecting value`, todos en la variante de truncado. Idéntico al crudo del implementador.

Las tasas completas se recalcularon además directamente de los JSONL del implementador y coinciden con su resumen (C1 18,4 % después; C4 21,1 % error). El límite del arnés (mutación en una llamada `k`, distribución de barreras y no probabilidad de producción) está bien documentado en `s6/informe.md` y se acepta como medición de F0.

---

## 6. Hallazgos

**F0-V1-01 · bajo · Línea base en clon/worktree no registrada en DSDD**
El plan pedía `git -C $DSDD_MAIN worktree add --detach $F0_WT $BASE_SHA`. Se usó un clon independiente (`baseline`) y una worktree detached vinculada solo al clon (`baseline-linked`), sin registrar nada en DSDD. Está declarado en `resumen.json` (`checkout_type`) y en el informe. Verificado: `HEAD`/árbol idénticos a `8b2a58b…`/`b39921a…`, 94 ficheros, árbol limpio, `dsdd` importado desde `baseline-linked/src`, 158/158 `OK` dos veces. No afecta al resultado; F1 debe usar una worktree registrada como prevé el plan.

**F0-V1-02 · bajo · Suites con carga concurrente**
Las cuatro ejecuciones G1 corrieron junto a fixtures y sondas, pese a que §5 pide no paralelizar. El propio resumen lo declara (`load`, `concurrent_load`). No hubo fallos ni saltos; los tiempos (468–555 s) no deben tomarse como presupuesto. Mi ejecución casi en solitario dio 462,677 s, coherente.

**F0-V1-03 · info · `.DS_Store` en el visor**
F0-A7 dice «solo `docs/`, `fixtures/` y, si hace falta, `tools/`». Hay un `.DS_Store` de 6 148 bytes con mtime 2026-12-05 00:26, anterior al trabajo de F0 (docs desde 01:59). Es ruido de macOS, no está versionado y borrarlo habría modificado un fichero del usuario; se preservó y documentó. No invalida el criterio.

**F0-V1-04 · info · Evidencia de rechazo del generador incompleta**
`rechazo-ruta.txt` solo muestra el error de `argparse`, sin la ruta intentada, y su texto (`below /private/tmp/dsdd-visual-f0`) no coincide con el del script actual (`below an F0 scratch directory`); `rechazo-ruta-continuacion.txt` sí coincide con la versión actual. La comprobación es correcta (yo la repetí con una ruta dentro de DSDD, exit 2, nada creado), pero el fichero no permite reproducir qué ruta se probó. Además, la lista de raíces permitidas incluye explícitamente el scratch del validador (`/private/tmp/dsdd-visual-f0-val`), lo que acopla el código a esta auditoría; no debilita el rechazo de DSDD, el visor, `~/.local/state` ni productos reales.

**F0-V1-05 · info (para F3) · `status` aborta con estado local corrupto**
C4 demuestra 35/166 errores deterministas con exit 2 al truncar un JSON de operación. No es un defecto de F0, pero F3 debe cubrirlo: hoy una lectura concurrente puede fallar en vez de degradar.

---

## 7. Desviaciones y límites aceptados

- Ubicación y tipo de checkout de G1 (F0-V1-01) y carga concurrente (F0-V1-02): declaradas, con equivalencia funcional demostrada.
- `.DS_Store` (F0-V1-03): preexistente, preservado.
- S1: la CLI no permite `scroll --direction right` ni desplaza el contenedor con `scroll down`; se usó `eval`/`scrollBy`, documentado. El gesto físico de trackpad, el ancho real del panel y el juicio visual quedan **PENDIENTE-USUARIO**.
- S4 caso real: **PENDIENTE-USUARIO**. El producto registrado (`Personal/FitOS/repos/fitos-docs`) no fue designado ni autorizado por el usuario para esta prueba y no se tocó; el criterio no lo da por cumplido.
- S7: la asociación agente↔task no es fiable con los datos actuales; el veredicto honesto es `NO VERIFICADO`, que es lo que exige el criterio.

---

## 8. Conclusión

F0 deja lo que el plan pedía: línea base reproducible (158/158 en cuatro ejecuciones y una quinta independiente), generador determinista que alcanza E19 y rechaza rutas prohibidas, hechos medidos de S4/S5/S6/S7, arranque de `uv` caracterizado, S1 automatizado con límites documentados y preservación estricta del entorno. Las salvedades son de método o de forma, están declaradas y no cambian ningún resultado.

**Veredicto: OK técnico.** Sin correcciones obligatorias antes de F1; las observaciones F0-V1-01/02/04 conviene incorporarlas al detalle de F1 y F0-V1-05 a F3. El OK completo queda condicionado a la evidencia del usuario para S1 manual y S4 real, que solo bloquea F5 según el plan.
