# F6 · Aceptación integral — plan detallado (v1)

**Fase:** F6 del [plan v4](../../plan-dsdd-visual.md) (§3.4, §11, §12.6 F6, §12.8, §13, §14, §15). **Fecha del detalle:** 5 de diciembre de 2026.
**Estado:** detallado; **sin implementar**. Lo redacta Claude; lo ejecutará otro agente (Codex u otro) como implementador. Este documento **no declara ningún OK ni valida nada**.
**Proceso decidido por el usuario:** F2–F5 se implementaron **sin auditoría ni cierre intermedio** y se auditarán **al final**. Por tanto F6 no exige ningún cierre previo (se prescinde de la puerta de admisión del §12.2 paso 0 y de «F5 OK técnico»), pero **tampoco hereda** ninguna validación: todo lo que F6 mida se mide de nuevo, y todo resultado se entrega como **evidencia para la auditoría final**, no como validación. La auditoría final queda **fuera** de F6 (la hace un agente distinto del implementador).
**Repos:** DSDD-Visual (`/Users/igoribanez/Documents/Personal/DSDD-Visual`, rama `main`, **sin commits**, todo sin seguimiento) y DSDD (solo lectura; pin **`d598d18aa522a1152371d7b8d2ac8b72c1ed3383`**, rama `visual-snapshot`, worktree `~/orca/workspaces/DSDD/visual-snapshot`, limpia en el momento de redactar).
**Estimación:** 2–4 jornadas (confianza baja). Sube sobre el 1,5–3 del plan v4 porque F6 absorbe la deuda de navegador de F5 (§2), que el plan v4 no preveía.

---

## 1. Propósito y alcance

Producir el **informe de aceptación** (`docs/fases/F6/informe-aceptacion.md`) con el estado honesto de A1–A27 y F6-A1…A6, a partir de ejecuciones reales y reproducibles:

1. G1, G2 y G3 completos sobre el pin y sobre el visor (§5, S2–S3).
2. **Medición de aceptación del ciclo completo** (§3.4 del plan v4): ≥ 2 sesiones × ≥ 30 ciclos, percentil nearest-rank, todo registrado (S4), más las mediciones **no exigidas** (2 × 50, muchos refs, contención, reintentos) por separado (S5).
3. Matriz E0–E27 → prueba concreta → evidencia, con los huecos declarados (S6).
4. Solo lectura (A5), robustez del servicio (A3/A18), seguridad de salida y de red (A23/A26) (S7–S8).
5. Prueba A4 con un agente sin contexto (S9); instalación limpia y `--offline` (S10).
6. Cierre de los escenarios de navegador que F5 dejó sin implementar (S11) y el E2E final (S12).
7. Consolidar los criterios **no verificados / no cumplidos de F2–F5** en una tabla única para el auditor final (§7).

**Fuera de alcance:** corregir defectos del producto, de DSDD o del contrato (se registran, §3-D3); la auditoría final; integrar la rama de DSDD; cualquier decisión de relajar un criterio; los puntos de §12.8 que solo puede hacer el usuario (se dejan **preparados**, §8).

---

## 2. Punto de partida (lo que hay y lo que no, comprobado en el repo)

| Hecho | Fuente | Consecuencia para F6 |
|---|---|---|
| F2–F5 implementadas, **no auditadas**. `compat/dsdd.json`: `cierre: null`, `auditado: false`. `docs/fases/estado.md` solo llega a F2 «En detalle» (desfasado). | `estado.md`, `compat/dsdd.json` | No citar «OK técnico» salvo F0 y F1. El informe lo dirá. `estado.md` lo actualiza el coordinador, no F6. |
| F3-A4 **No cumple**: no hay plazo absoluto en `snapshot` (el descubrimiento de producto y las lecturas locales no están bajo `--budget`). | `F3/informe-implementacion.md` | A3/A18 dependen del plazo externo del visor (`runner.py`: `timeout_for = clamp(3·intervalo, 30, 600)`, `killpg`). S8 lo prueba con un descubrimiento colgado real. |
| F3 midió `snapshot` **sin** `uv` y con el python del `.venv` (mediana 1,662 s, p95 1,732 s, n = 30, una sesión). | `F3/evidencia/medicion/*.summary.json` (`includes_uv_startup: false`) | **No es la medición de aceptación.** S4 mide el ciclo completo real (`uv run --script` + validación + fusión + publicación + HTTP). No se citan las cifras de F3 como resultado. |
| F5: A1–A7 y A11 «No verificado íntegramente»; A3 con 1 px de desviación del `sticky`; arnés de navegador sin `mix`, `wide8`, `tall`, `partial`, `failed`, `live`, `refresh`, `stall`, `a11y`, `render` completos; batería hostil solo con un título; T200–T219 no individualizados. | `F5/informe-implementacion.md` | F6-A1 exige «G3 completos»: S11 cierra el arnés (es **código de prueba**, no de producto). |
| F5: E2E aislado con 40 tarjetas y 407 ficheros idénticos; un producto sintético, no real. | `F5/evidencia/e2e/` | S12 lo repite sobre el estado final. |
| F4: pendientes declarados: cliente que no lee `stdin`, SIGTERM durante un ciclo, cliente HTTP lento / cabecera enorme, servicio vivo tras cada fallo posterior a la identificación (F4-A2/A4/A5/A6). | `F4/informe-implementacion.md` | S8 los cubre porque A3/A5/A18 se apoyan en ellos. |
| F2: F2-A8 **No cumple** (`phases.blocked_by: null` ante findings desconocidos, ampliación del contrato); F2-A4/5/7/9/10/13 incompletos. | `F2/informe-implementacion.md` | Se heredan como límite; F6 no los repara ni los cierra. |
| **No hay commits en DSDD-Visual.** El «HEAD del visor» del plan v4 (F6-A1) no existe. | `git status` en el repo | Identificar el visor por **manifiesto SHA-256 + `dirty_hash`** (D12 de F5), no por SHA. No se hacen commits (§3-D4). |
| El generador de fixtures que usó F5 es una **copia fuera del repo** (`/private/tmp/dsdd-visual-f5/build.py`, sha256 `34f5e1fa…`), con rutas fijas a F5 y distinta de `fixtures/build_f3_fixture.py` (`0bd21d9a…`); F3 registró el generador `2761694d…`, que ya no coincide con ninguno de los dos ficheros actuales. | `sha256sum`, `F3/evidencia/medicion/e19-30-final.summary.json` | **La reproducibilidad exigida por §3.4 no está garantizada hoy.** S1 la resuelve antes de medir. |
| `README.md` aún dice «La página actual solo muestra estado e informes» (obsoleto tras F5). | `README.md` | Hallazgo documental; lo corrige el implementador solo si el usuario lo autoriza (§3-D3). |
| Python 3.15.2, `uv` 0.13.8, `node` y Orca 1.4.290 (runtime `ready`) disponibles; **`python` no existe, solo `python3`**; el entorno de DSDD usa `~/Documents/Personal/DSDD/.venv/bin/python`. | `which`, `orca status` | Los comandos de este plan usan `python3` para el visor y el intérprete del `.venv` de DSDD para DSDD. |

---

## 3. Decisiones y restricciones

### 3.1 Decisiones de este detalle (no se reabren sin motivo técnico)

| # | Decisión | Motivo |
|---|---|---|
| D1 | **Nada se declara «cumple» sin un fichero en `evidencia/` que lo respalde** (F6-A6). Estados permitidos: `cumple`, `no cumple`, `no verificado`, `pendiente del usuario`. Un criterio con una parte no ejecutada es `no verificado`, aunque el resto pase. | Plan v4 F6-A5/A6; evita repetir el patrón de F5. |
| D2 | **Los resultados se publican sea cual sea su valor** (p95 > 10 s, fallos, inestabilidad). No se descartan ciclos, no se repiten sesiones «malas» para sustituirlas: una sesión repetida se **añade** y se registran ambas. | §3.4 del plan v4, F6-A2. |
| D3 | **F6 no corrige código de producto.** Un defecto hallado se registra como `F6-H-nn` (severidad, evidencia, criterio afectado) y el criterio queda `no cumple`/`no verificado`. Se permite escribir solo: `scripts/` y `tests/**` nuevos o ampliados del visor, `fixtures/**` nuevos, `docs/fases/F6/**`. Cambiar `src/`, `static/`, `contract/`, `compat/`, `docs/api.md`, `README.md`, `CLAUDE.md`, `AGENTS.md` o DSDD requiere decisión del usuario (enmienda `F5.a`/`Fn.a`, §12.5). | §12.6 F6: «solo lectura salvo correcciones por enmienda». |
| D4 | **Sin commits ni `git add` en DSDD-Visual**; DSDD no se escribe. El visor se identifica con manifiesto SHA-256 de todo el árbol salvo `.DS_Store`, `__pycache__`, `docs/fases/F6/evidencia/**` y `.git`. | D12 de F5; preservar el árbol sin versionar del usuario. |
| D5 | **Sesión de medición** = un proceso `dsdd-visual` nuevo, un fixture **reconstruido** con el generador, y un hueco ≥ 15 min respecto a la sesión anterior sin ejecutar nada pesado en la máquina. Se registra la hora y la carga al empezar y al terminar. Son **≥ 2 sesiones**, S4-A y S4-B. | §3.4: «sesiones separadas»; no hay definición más precisa en el plan v4, esta es la propuesta de F6. |
| D6 | **Método de medida (externo y sin tocar el producto).** Cada ciclo: `t0 = time.monotonic()` justo antes de `GET /api/refresh` con `accepted:true`; se sondea `GET /api/snapshot` cada 20 ms hasta ver `generation > g0` y `status.cycle_running == false`; `t1` = instante de esa respuesta; `duración = t1 − t0`. El ciclo arranca de inmediato porque `refresh()` activa `wake` (`cycle.py`). Se guarda también `status.last_cycle.duration_ms` (interno) para contrastar, sin sustituir a la medida externa. Si `refresh` responde `too-soon`/`running`, se espera y se reintenta y se **registra** el rechazo; `t0` es siempre el de la petición aceptada. Plazo del observador por ciclo: 60 s (> 3 × 10 s y > 30 s del plazo del visor); si vence, el ciclo es `timeout-observador` y cuenta como > 10 s. | Mide «lanzamiento del proceso hasta estado accesible» con el reloj monotónico exigido, sin instrumentar el visor. |
| D7 | **Cuenta de ciclos y percentil.** `n ≥ 30` ciclos consecutivos por sesión, **todos** incluidos, también el primero y los fallidos. p95 nearest-rank = valor ordenado de índice `ceil(0,95·n)` (1-based): n = 30 → el 29.º; n = 60 → el 57.º. Se calcula por sesión y combinado. Fallo o timeout = «> 10 s». Se informa además el primer ciclo por separado, solo como dato. El **arranque** (lanzamiento del proceso → URL impresa, incluye el primer ciclo interno) se mide y publica como fila aparte (`arranque`), **no** entra en el p95 de ciclos: es una decisión de F6, declarada en el informe. | §3.4; la ambigüedad sobre el arranque se resuelve a la vista. |
| D8 | **Sesión adicional de intervalo natural (S4-C)**, no cuenta en el p95 combinado: 30 ciclos con `--interval 10` sin `refresh`, para comprobar A18/A19 (inicio a inicio ≥ 10 s o «ciclo lento», nunca solape, edad viva). `t0` aquí se infiere del `started_at` publicado, con la imprecisión declarada. | Distingue duración, intervalo y edad observable (§3.4). |
| D9 | **El generador de fixtures pasa a ser un fichero del repo** (`fixtures/build_fixture_f6.py`), copia exacta de la versión usada en F5/F3 con **solo** las rutas de scratch parametrizadas; se registra el `diff` contra `/private/tmp/dsdd-visual-f5/build.py` (si todavía existe) y el SHA-256. Si la copia de F5 ya no existe, se parte de `fixtures/build_fixture.py` y se declara que **no se puede probar equivalencia** con el generador usado en F3/F5. | Reproducibilidad exigida por §3.4; hoy depende de `/private/tmp`. |
| D10 | **Aislamiento total**: raíz `/private/tmp/dsdd-visual-f6/` (fixtures, clon del pin, caché de `uv`, config, `TMPDIR`, instalación de la herramienta). Entorno de cada comando: `PYTHONDONTWRITEBYTECODE=1`, `XDG_CONFIG_HOME`, `UV_CACHE_DIR`, `DSDD_HOOK_STATE`, `DSDD_STATE_DIR`, `TMPDIR` dentro de esa raíz y, para git, `GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null`. Nunca `~/.local/state/dsdd`, nunca un producto real, nunca el árbol de `~/Documents/Personal/DSDD` ni las worktrees ajenas. | R2/R3 de F5; A5. |
| D11 | **Pin = clon local aislado**, no la worktree: `git clone --local --no-hardlinks ~/orca/workspaces/DSDD/visual-snapshot /private/tmp/dsdd-visual-f6/dsdd-pin && git -C … checkout d598d18aa522a1152371d7b8d2ac8b72c1ed3383`. Antes se registra `git rev-parse HEAD` y `git status --porcelain` de la worktree (debe ser limpia y `d598d18`); si no lo es, **parar** y preguntar al coordinador. | Si la rama avanzó, el pin deja de describir lo medido. |
| D12 | **`python3 -I` para todo script que lea artefactos descargados o de terceros**; ninguno se ejecuta desde dentro de un directorio de fixtures. Los scripts de F6 viven en `scripts/` y `fixtures/` del visor. | Higiene del entorno. |
| D13 | **Sin red** salvo `127.0.0.1` y los pasos marcados «con red» de S10, que **solo se ejecutan con autorización explícita del usuario** (§8). Sin ella: `no verificado`/`pendiente del usuario`, nunca «cumple». | §12.8, A26. |
| D14 | **El resultado de la prueba A4 se juzga contra una clave escrita antes** (`evidencia/a4/clave.md`, con su SHA-256 anotado antes de lanzar al agente). | Evita ajustar el criterio a la respuesta. |
| D15 | **Interpretación del `sticky` de A24 (requiere confirmación del usuario).** F5 midió 1 px entre la cabecera `sticky` y el borde exterior del contenedor (hay borde de 1 px). F6 mide **ambas cosas** y las registra: (a) la desviación literal respecto del borde exterior; (b) que la cabecera/etiqueta queda dentro del área visible del contenedor y **no tapada** (`elementFromPoint` en su centro devuelve ella misma). El criterio de plan v4 A24 es «mantiene cabeceras y etiquetas visibles»: se declara `cumple` solo si (b) y si (a) ≤ `border-width` del contenedor, **y** el informe dice expresamente «desviación de N px por el borde», no «0 px». Si el usuario prefiere el literal 0 px, el criterio queda `no cumple`. | F5 se negó a afirmar 0 px literal; no se decide en silencio. |

### 3.2 Restricciones

| ID | Restricción |
|---|---|
| R1 | **Antes y después** de toda la fase: huellas (SHA-256 de contenido) de `docs/`, `fixtures/`, `contract/`, `compat/`, `src/`, `tests/` del visor (salvo lo que F6 añada), de `~/Documents/Personal/DSDD` (HEAD, `git status`, hash de los ficheros sin seguimiento), de las tres worktrees (HEAD + `git status`) y de `~/.local/state/dsdd`, con el mismo método de F5 (`docs/fases/F5/evidencia/entorno/`). Cualquier diferencia no explicada por una escritura permitida (D3) es hallazgo alto. |
| R2 | **Navegador de Orca**: solo pestañas creadas por el script, cierre en `finally`, un servidor de prueba por ejecución en `127.0.0.1` con puerto efímero (R5 de F5). No se listan pestañas del usuario. |
| R3 | **Sin atribución a la IA** en código, documentos, evidencia y transcripciones guardadas (regla global del usuario). Búsqueda de control en el manifiesto. |
| R4 | **No debilitar pruebas** existentes ni saltar ninguna. Una prueba que alterna resultado se ejecuta ≥ 3 veces y es hallazgo alto hasta estabilizarla (§12.4). |
| R5 | Si el plan es ambiguo o contradictorio, el implementador devuelve `bloqueado` con la pregunta en lugar de decidir. |
| R6 | Mientras dure una sesión S4, **no se ejecuta nada más pesado** en la máquina (ni G1, ni otro agente, ni build) y se registra la carga (`uptime`, `ps -axo pcpu,pid,comm -r | head`). Si `loadavg` 1 min > 2,0 al empezar, esperar y registrar; el umbral es propuesta de F6, no del plan v4. |

---

## 4. Estructura de evidencia

`docs/fases/F6/evidencia/<paso>/…` con salida **completa** de cada comando (stdout, stderr, código de salida, comando exacto, hora), resultados crudos (`.jsonl`), y un `manifiesto-sha256.txt` final. El informe enlaza cada criterio a un fichero. Capturas: solo regresión, no oráculo.

```
evidencia/{entorno,generador,g1,g2,g3,medicion,e-matriz,no-escritura,robustez,seguridad,a4,instalacion,navegador,e2e}/
```

---

## 5. Pasos

Cada paso termina con su criterio de salida. Si falla, se registra y se continúa con los independientes; los dependientes quedan `no verificado` con el motivo.

### S0 · Huella inicial y entorno (≈ 0,25 d)

1. Registrar `uname -a`, `sw_vers`, `sysctl -n machdep.cpu.brand_string hw.ncpu hw.memsize`, `python3 --version`, `uv --version`, `node --version`, `git --version`, `orca status --json` (versión 1.4.290, runtime `ready`), `pmset -g batt`, `uptime`.
2. Huellas de R1 (**antes**). Worktree del pin: `git rev-parse HEAD` = `d598d18…`, `git status --porcelain` vacío (si no, parar, D11).
3. Crear `/private/tmp/dsdd-visual-f6/` y el clon del pin (D11). Verificar `compat/dsdd.json.schema_sha256` frente al esquema del clon y `scripts/sync_contract.py` (35 ficheros, como F5-A10) para confirmar que el contrato del visor sigue coincidiendo con el pin.
4. Identificar el visor: manifiesto SHA-256 (D4).

**Salida:** `evidencia/entorno/{antes,pin,versiones}.txt`. Parar si el pin no coincide.

### S1 · Generador reproducible y fixtures (≈ 0,25 d)

1. Crear `fixtures/build_fixture_f6.py` (D9), registrar su SHA-256 y el diff; ejecutarlo con `python3 -I` sobre el clon del pin.
2. Construir con el mismo generador y parámetros (guardados en `evidencia/generador/parametros.json`):
   - **E19** (preset `e19`): 2 proposals × 20 tasks.
   - **E19x4**: el mismo con 4 tasks en `implementing` (preset `custom`, `--task-state`), para cubrir la banda «3–4».
   - **E19-50**: 2 × 50 (`custom`, `--proposals 2 --tasks-per-proposal 50`).
   - **E19-refs**: 2 × 20 con `--extra-refs 200` y otra con `--extra-refs 1000` (techo del generador; si la creación falla o tarda de más se registra).
   - Un fixture por sesión (S4-A, S4-B, S4-C): **reconstruido**, no copiado.
3. Verificar cada uno con `fixtures/verify_fixture.py` y con un recuento independiente leído de la API del visor: **40 tasks**, `implementing` 3 (o 4), 1 integrada, 1 implementada, 1 planificada, 1 cancelada, 1 hallazgo bloqueante de fase, dependencias; registrar `git for-each-ref | wc -l` por repo y el número de claves de caché si está disponible. Una sesión con un fixture que no cumpla la mezcla **no es válida** y se reconstruye (queda registrada).

**Salida:** `evidencia/generador/`. Criterio: mezcla comprobada; sin ella S4 no arranca.

### S2 · G1 y G2 sobre el pin (≈ 0,5 d de reloj, mayormente espera)

- **G1**: suite completa de DSDD en el clon del pin, con el intérprete del `.venv` de DSDD, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR` aislado:
  `cd /private/tmp/dsdd-visual-f6/dsdd-pin && PYTHONPATH=src ~/Documents/Personal/DSDD/.venv/bin/python -m unittest discover -s tests -v > …/g1/run-1.txt 2>&1; echo $? > …/g1/run-1.exit`.
  F3 registró 202 pruebas y 462 s **corriendo sola**: no se ejecuta nada más en paralelo. Se guarda el listado de IDs y se compara con `F3/evidencia/g1/` (los 188 de F2 y los 202 de F3): cualquier ID perdido o saltado se registra. **Una ejecución**; si hay un fallo o resultado intermitente, **tres** (R4).
- **G2** (`tests/test_snapshot*.py` y los de coherencia): se ejecutan **tres veces** por separado, aunque estén dentro de G1, para detectar intermitencia.
- Se registra cuántas pruebas dependen de `sleep`/reloj real (grep) como riesgo de intermitencia, sin cambiarlas.

**Criterio F6-A1 (parte DSDD):** 0 fallos/errores/saltos y exit 0. «El pin» aquí es el SHA de `compat/dsdd.json`.

### S3 · G3 completo del visor (≈ 0,25 d + S11)

1. `PYTHONPATH=src python3 -m unittest discover -s tests -v`, **tres veces**, entorno aislado (D10). Registrar IDs y compararlos con `F5/evidencia/g3/ids.txt` (36 pruebas en F5).
2. `node tests/js/model.test.js` por separado (el wrapper `test_model_js` falla claramente si falta `node`).
3. G3-navegador: depende de S11; hasta entonces, F6-A1 es `no verificado` en su parte de navegador.
4. Reportar los `T200–T219`: F5 los combinó en un test; S11 los individualiza (§S11.3).

### S4 · Medición de aceptación del ciclo completo — A17 / F6-A2 (≈ 0,75 d de reloj)

**Instrumento nuevo:** `scripts/measure_cycle.py` (código de prueba, D3), `python3 -I scripts/measure_cycle.py --session A --fixture … --dsdd … --cycles 30 --out evidencia/medicion/`. Hace, sin importar `dsdd_visual`:

1. Antes: condiciones (S0), `loadavg`, top procesos, `dirty_hash` del harness leído de la API, comprobación de la mezcla (S1.3). Si `loadavg` 1 min > 2,0, esperar (R6).
2. Lanzar el **ejecutable instalado** `dsdd-visual` (S10; si S10 no está hecho, el mismo comando que F5 usa: `/private/tmp/dsdd-visual-f6/bin/dsdd-visual --root … --dsdd /private/tmp/dsdd-visual-f6/dsdd-pin --state-dir … --port 0 --interval 10`), bajo `caffeinate -i` para evitar suspensión (se registra). Medir y registrar `arranque` (D7).
3. Bucle D6 de **≥ 30 ciclos consecutivos**, pausa de 1,2 s entre ciclos (el límite `too-soon` del visor es 1 s). Por ciclo se guarda una línea JSON: `n`, `t0`, `t1`, `wall_s`, `generation`, `last_cycle.duration_ms/ok/error_code/exit_code`, `overall`, `consistency.stable/attempts/changed`, `slow`, `notices`, rechazos de `refresh`.
4. Después: segunda lectura de condiciones, huellas del fixture (A5, §S7), terminación del proceso con SIGTERM y comprobación de que no queda ningún hijo (`pgrep -f`).
5. Estadísticas (D7): mediana, p95 nearest-rank, máximo, nº > 10 s, fallos/timeouts **con denominador** (`k/n`), por sesión y combinado; **todos los intentos** en el `.jsonl`; script de resumen separado (`scripts/summarize_cycle.py`) con una **comprobación independiente** del percentil (implementación alternativa en el propio test de ese script) y un test unitario con valores conocidos (p. ej. 1..30 → p95 = 29; 1..60 → 57).

**Sesiones:** S4-A y S4-B (D5, cuentan para A17); S4-C intervalo natural (D8, informativa).
**Presupuesto de diseño ≤ 5 s** de `snapshot`: se compara con la mediana y p95 y se anota si se cumple, sin ser criterio.
**Resultado:** el informe publica el p95 combinado; si > 10 s, «no cumple» **y** la frescura real (mediana de la edad observable en la barra, medida en S4-C) con el motivo (desglose: `uv` vs `snapshot`, con la duración interna de `last_cycle` y la medida de `uv` de `fixtures/measure_uv.py` si aplica). Declarar siempre: dos sesiones de 30 muestras **no** garantizan la cola; máquina única; caché de SO caliente; fixture sintético; sin producto real.

**Criterio F6-A2:** método de §3.4 ejecutado con todos sus campos; estado de A17 según el resultado (no maquillar).

### S5 · Mediciones adicionales no exigidas (≈ 0,25 d)

Cada una con el mismo instrumento, `n` indicado, **publicada sin ser requisito** (§3.4):
- **2 × 50** (`E19-50`): n = 10 (una medida de 478,8 s en el spike justifica cautela; fijar el plazo de observador a 120 s para esta y declararlo).
- **Muchos refs** (200 y 1000): n = 10 cada uno.
- **Contención de CPU**: n = 15 con `ncpu/2` procesos `yes >/dev/null` en segundo plano, detenidos al final y comprobado con `pgrep`.
- **Reintentos de coherencia**: n = 15 mientras un script muta **solo el fixture de scratch** (mover una ref cada 300–500 ms); se registra `attempts`, `stable`, `changed`, nº de ciclos «lentos». Es la única medición donde se espera `stable=false`; no se compara con el p95 de A17.
- **Caché de SO fría y arranque en frío de `uv`**: la purga de la caché de página exige `sudo purge` (entorno del usuario) y el `uv` en frío exige red para PyYAML 6.0.3: **`no verificado`/pendiente del usuario** salvo autorización (§8). No se simula con otra cosa.
- **4 en `implementing`** (`E19x4`): n = 30 en una sesión, informativa.

### S6 · Matriz E0–E27 → prueba → evidencia (≈ 0,5 d)

1. Construir `evidencia/e-matriz/matriz.md` con una fila por escenario del §11 del plan v4: **capa dueña** (tabla «Propiedad de los escenarios»), **prueba(s)** que lo ejercitan (fichero y ID) o «ninguna», y **estado**: `ejecutado en F6` (G1/G2/G3 o sonda), `existe, no demostrado el mapeo`, `hueco`. Hoy los IDs de prueba no llevan el número de escenario (solo hay una referencia a `E19` en el código de tests del visor): el mapeo requiere **leer** las pruebas, y se guarda con la cita `fichero:línea`. Nadie puede marcar un escenario `cubierto` por nombre parecido.
2. Escenarios que el generador **sí** puede construir y para los que no haya prueba (candidatos: E1/E1b borrador, E2, E3, E4, E5, E6/E6b, E8, E9, E10, E12 y E20–E22): se ejecuta una **sonda no incluida en la suite** — fixture del generador, `snapshot` real por el `run_snapshot` del visor, y **expectativa escrita antes** (`evidencia/e-matriz/esperado-<E>.json`, derivada de los parámetros del generador, no de la salida). Presupuesto: 0,25 d; las que no entren se declaran `no verificado`. Escenarios no construibles con el generador (E7 — el productor no emite `unclassified`, D10 de F5 —, E11, E13/E14 ya cubiertos por F4, E21, E23 y E24 con barreras) quedan con la capa que ya los prueba **si la hay**, o `hueco`.
3. F6 **no añade pruebas a DSDD** (D3): los huecos de capa DSDD se listan como `no verificado` con el escenario.
4. Resultado esperado del informe: una tabla completa **con huecos visibles**; no se promete E0–E27 cubiertos.

### S7 · Solo lectura (A5) y N ciclos (≈ 0,25 d, mezclado con S4/S5)

- Antes/después de **cada sesión S4/S5** y del E2E: hash de todo el contenido del fixture (docs, repos con `.git`, estado, `operations/`, `hooks/`) + **recuento de ficheros de `operations/`** + checkout del harness (`git status --porcelain` y hash de ficheros sin seguimiento, `find -newer` sobre el clon) + `~/.local/state/dsdd`. Idéntico salvo artefactos ignorados **documentados** (si aparece `__pycache__`, es hallazgo: el runner fija `PYTHONDONTWRITEBYTECODE=1`).
- Único método HTTP aceptado: durante S4 el observador registra todos los métodos que emite; una sonda aparte envía `POST/PUT/DELETE/PATCH/OPTIONS/HEAD` y espera 405 (o la respuesta definida en `docs/api.md`); se guarda la tabla.

### S8 · Robustez y seguridad del servicio — A3, A18, A22, A23, A26 (≈ 0,5 d)

Sondas en scratch, cada una con **comando, resultado esperado escrito antes y evidencia**:

| ID | Sonda | Esperado (de `plan` v4/`api.md`) |
|---|---|---|
| R-1 | Descubrimiento colgado (F3-A4): sustituir `scripts/workflow.py` **del clon** por un `sleep` (un harness falso en scratch, no el pin) y arrancar el visor con `--interval 1` tras un ciclo bueno | El ciclo termina a los `max(30, 3·intervalo)` s con `visor-timeout`, el grupo de procesos desaparece (`pgrep`), la vista anterior se conserva con `overall=failed`, el servicio sigue respondiendo |
| R-2 | Hijo que ignora SIGTERM y escribe sin parar | Muerte por SIGKILL en ≤ 2 s tras el plazo; salida limitada, no se acepta como válida |
| R-3 | `SIGTERM`/`SIGINT` al visor **durante** un ciclo (F4-A4) | Termina en < 10 s, sin procesos huérfanos y sin traza; se registra el código de salida real (`cli.py` devuelve 0 tras un apagado por señal en el bucle) y se contrasta con `docs/api.md` |
| R-4 | Fallo posterior a la identificación (F4-A6): producto movido, manifiesto roto, esquema no soportado, JSON truncado, salida > 16 MiB, `exit` 2/3/4/5 del harness | Servicio vivo; informe visible; backoff solo en permanentes (observar `backoff_s`: 10, 20, 40, 60, 60…); vuelve a `ok` al reparar |
| R-5 | Cliente HTTP lento / mitad de petición / cabecera de 1 MiB / 200 conexiones abiertas sin cerrar | No se bloquea el ciclo ni las demás peticiones, o se documenta el límite real (no se asume) |
| R-6 | A22: `schema.version` desconocida, `harness.commit` ≠ pin | Rechazo con informe antes de fusionar; aviso `compat-mismatch` |
| R-7 | **A26 (sin red ni IA en funcionamiento normal):** arrancar bajo `sandbox-exec` con perfil que permita solo loopback (si macOS lo permite) y, **además**, muestrear `lsof -nP -i -a -p <pid-visor y descendientes>` cada 0,5 s durante 3 ciclos; `grep` estático de `socket`, `urllib`, `http.client`, `requests`, `anthropic`, `openai` en `src/` y de `http(s)://` externas en `static/` | Ninguna conexión que no sea `127.0.0.1`; si `sandbox-exec` no está disponible o no funciona, el criterio es `no verificado` en esa parte y se dice |
| R-8 | A23 en el navegador (S11): batería hostil completa | ver S11 |

Cualquier sonda que deje un proceso vivo es hallazgo alto. Todo proceso lanzado por F6 se cierra en `finally`.

### S9 · A4 con un agente sin contexto — F6-A4 (≈ 0,25 d)

1. Generar los informes de **E13** (dos productos), **E14** (ninguno) y **E15** (manifiesto inválido) con el visor real contra scratch, **nuevos** (los de F4 están en `F4/evidencia/informes/` y se pueden reutilizar solo como control). Los informes contienen rutas y versiones reales: revisar que no incluyan nada ajeno al fixture.
2. Escribir antes `evidencia/a4/clave.md` (causa real de cada uno: `Cannot discover a DSDD product`, dos candidatos, manifiesto inválido, y el paso siguiente correcto) y anotar su SHA-256 (D14).
3. Lanzar una sesión de agente **nueva**, sin acceso al repo ni a este plan, con **solo** el texto del informe y la pregunta «¿cuál es la causa y qué harías?». Opciones: `claude -p` en un directorio vacío temporal con herramientas desactivadas, o un worker de Orca sin worktree. Se guarda la transcripción íntegra. Una sesión por informe (3), sin reintentos. Si el entorno no permite lanzar un agente aislado → `no verificado`, no «cumple».
4. Juicio contra la clave (distinto del agente que lo generó). Un acierto parcial se registra como tal. Límite declarado: n = 3 y un solo modelo.

### S10 · Instalación limpia y `--offline` — A25 / F6-A3 (≈ 0,25 d)

- **Sin red (siempre ejecutable):** `UV_CACHE_DIR=/private/tmp/dsdd-visual-f6/uv-vacia`, `UV_OFFLINE=1`, `uv tool install --editable …` con caché **vacía** debe **fallar con un mensaje comprensible** (necesita `setuptools`); se registra. Luego con la caché de F5 copiada (warm), como hizo F4: `UV_TOOL_DIR`/`UV_TOOL_BIN_DIR` dentro de scratch, instalación editable offline, arranque desde la carpeta de un producto de prueba **sin argumentos** salvo `DSDD_ROOT` (A1), y segundo arranque con `--offline`/`UV_OFFLINE=1`. Registrar tiempos, salida y `uv tool list`.
- **Con red real (solo con autorización del usuario, D13):** `UV_CACHE_DIR` nuevo y vacío → instalación y arranque → `UV_OFFLINE=1` y nuevo arranque. Se registra qué paquetes se descargaron (setuptools, PyYAML 6.0.3 y los que `uv` indique).
- **Criterio F6-A3:** «caché vacía → arranque → `--offline`» solo es `cumple` si se ejecutó con red real; sin ella: `no verificado` (parte fría) y `cumple`/`no cumple` solo para la parte offline desde caché caliente, con ese nombre.

### S11 · Navegador (G3-navegador) y Orca — A6–A16, A19, A20, A23, A24 (≈ 1–1,5 d)

Esta es la **deuda de F5**: sin ella F6-A1 no puede ser «verde» completo. Solo se toca `scripts/browser_check.py`, `tests/support/view_cases.py` (si hace falta, **añadiendo** casos) y evidencia.

1. **Ampliar `scripts/browser_check.py`** con los escenarios que F5 §7.2 prescribió y no se hicieron: `mix`, `wide8`, `tall`, `hostile`, `partial`, `failed`, `live`, `refresh`, `stall`, `a11y`, `sticky`, `console`, `render` (más `--scenario`, `--out`, `--repeat`), con las comprobaciones **numéricas** que F5 §7.2 lista. Cada escenario: expectativa escrita en el código antes de medir, no ajustada a la salida.
2. **Batería hostil completa (A23/E27)** en **todos** los campos de texto del contrato (títulos, motivos, hallazgos, preguntas, proposals, repos, refs, informes, `notice`, `harness.commit`, `product.name`), con `<script>alert(1)</script>`, `"><img src=x onerror=window.__pwned=1>`, `javascript:`, `</details><h1>`, U+202E, ceros anchos y 200 000 caracteres. Comprobar `window.__pwned` indefinido, solo los 3 `<script>` esperados, ningún `img`/`iframe`/`a[href^=javascript]`, ancho sin desbordamiento, cabecera `sticky` intacta.
3. **T200–T219 individualizados:** separar el test único de 14 casos del modelo en pruebas con nombre (`test_T2xx_…`) **sin** cambiar lo que comprueban, y mantener los existentes; añadir una prueba que falle si falta un ID de la lista.
4. **Geometría y `sticky` (A24, D15)** a 600/900/1400 con `tall` y `wide8`: ambos ejes se desplazan (`scrollBy/scrollTo`, registrar también `orca scroll` sin darlo por prueba), cabeceras y etiquetas visibles, desviación (a) y visibilidad (b) de D15.
5. **A20/A19/A12–A16:** casos de `partial`, `failed`, `live`, `stall` y «edad viva» con la expectativa de §5 de `F5/plan.md` (matriz normativa); A14: ninguna operación atenuada/agrupada/ocultada por edad (E23, comparar estilos computados de edad 5 s y 5 h).
6. **Repetición:** `--repeat 3` completo; cualquier diferencia entre repeticiones es fallo. Orca 1.4.290; si `orca status` no está `ready`, `NO VERIFICADO` con código 3 (nunca «pasa»).
7. **Lo que la CLI no puede**: trackpad, panel real ≥ 50 %, apariencia, zoom 200 %, VoiceOver y otros navegadores → no se simulan; quedan en el protocolo del usuario (§8) y como `pendiente del usuario`.

### S12 · E2E final con DSDD real (≈ 0,25 d)

Repetir `tests/support/e2e_board.py` (hoy con rutas fijas a F5: ajustar rutas a F6 **copiando** el script a `scripts/`, D3) sobre el fixture E19 de S1, el pin D11 y el ejecutable de S10: 40 tarjetas para las 40 tasks de la API, estados requeridos, hallazgo y dependencia visibles, consola limpia, fixture idéntico (S7). Un producto sintético: sigue sin ser un producto real.

### S13 · Cierre (≈ 0,25 d)

1. Huellas de R1 (**después**) y comparación; cualquier diferencia → hallazgo.
2. `evidencia/manifiesto-sha256.txt` de todo `docs/fases/F6/`, más el manifiesto del visor (D4).
3. Búsqueda de atribución a IA (R3) y de rutas personales ajenas en la evidencia a compartir.
4. Redactar `informe-aceptacion.md` (§6) y `hallazgos-para-auditoria-final.md` (§7).
5. Apagar procesos, cerrar pestañas, listar lo creado en `/private/tmp/dsdd-visual-f6/` (se conserva; no se borra nada sin permiso).

---

## 6. Informe de aceptación (formato)

`informe-aceptacion.md` empieza por una advertencia fija: «F2–F5 no están auditadas; esto es evidencia para la auditoría final, no una validación». Contiene: (1) identificación (pin, manifiesto del visor, `dirty_hash`, máquina, versiones); (2) resultados crudos enlazados y estadísticas de S4/S5; (3) **tabla A1–A27 y F6-A1…A6** con estado (D1), evidencia enlazada y límites; (4) matriz E0–E27 (S6); (5) hallazgos `F6-H-nn`; (6) estimación real frente a 2–4 jornadas; (7) revisión de §14 del plan v4: limitaciones **nuevas o desactualizadas** que F6 propone añadir (p. ej. «sin plazo absoluto en `snapshot`», «`stable` no detecta ABA», `README.md` desfasado), **sin editar** el plan v4.

### Mapa criterio → paso → evidencia mínima y límites conocidos de partida

| Criterio | Paso | Lo que ya se sabe (no es resultado de F6) |
|---|---|---|
| A1 | S10 | F4 lo probó con editable offline; F6 lo rehace |
| A2, A3, A4 | S8, S9 | F4: informes E13/E14/E15 con exit 3/2/3; A6 de F4 incompleto |
| A5 | S7 | F2–F5 midieron en sus fixtures; F6 lo repite en S4/S5/S12 |
| A6–A16 | S6, S11 | modelo cubierto en node; DOM de todos los tipos sin comprobar (F5-A4/A5) |
| A17 | S4, S5 | F3: 1,66 s **sin `uv`**; resultado del ciclo completo, desconocido |
| A18–A20 | S4-C, S8, S11 | F5-A6 sin navegador |
| A21 | S2 | contrato fijado y sincronizado; equivalencia con `status` depende de F2/F3 sin auditar |
| A22 | S8 | R-6 |
| A23 | S11 | solo un título hostil probado |
| A24 | S11 + usuario | automatizado: 1 px de desviación (D15); manual: pendiente del usuario |
| A25 | S10 | parte fría necesita red |
| A26 | S8 R-7 | no probado hasta hoy |
| A27 | S13 | §14 del plan v4 |

---

## 7. Entregable para la auditoría final

`hallazgos-para-auditoria-final.md`: tabla única **F2–F6** con cada criterio `no cumple` / `no verificado íntegramente` heredado (F2-A4/5/7/8/9/10/13, F3-A2/3/4, F4-A2/4/5/6/10, F5-A1…A7/A11) y el estado en que F6 lo deja (`reverificado`, `sigue sin verificar`, `no cumple`), de modo que el auditor no tenga que reconstruirlo. No incluye opinión de validez.

---

## 8. Entorno del usuario (`PENDIENTE-USUARIO`; F6 solo lo deja preparado)

| Qué | Preparación de F6 |
|---|---|
| A24 manual: panel de Orca ≥ 50 %, trackpad, apariencia, zoom 200 %, teclado, VoiceOver, otros navegadores | Actualizar `F5/protocolo-manual.md` **no** (D3): F6 entrega `evidencia/navegador/protocolo-manual-F6.md` con el comando de arranque sobre los fixtures de S1, la lista de comprobaciones y la tabla de registro (versión de Orca, tamaño del panel, captura, resultado) |
| Instalación con red real (S10) | Comando exacto y aviso de qué se descargará; **no se ejecuta sin «sí» del usuario** |
| Caché de SO fría (`sudo purge`) | Comando y razón; no se ejecuta |
| Producto DSDD real (O6) | Opcional; si el usuario aporta un producto, repetir S4 con n = 30 **en solo lectura** y declararlo aparte |
| Integración de la rama de DSDD y primer commit del visor | Decisión del usuario; F6 no los hace |
| Confirmar D15 (0 px literal o desviación del borde) y la política de commits | Pregunta explícita al coordinador antes de S11 |

---

## 9. Riesgos y límites (honestos)

1. **El p95 puede superar 10 s** con `uv` y la validación: no se sabe. Se publica tal cual; no hay medida previa del ciclo completo con el ejecutable real.
2. **Dos sesiones de 30 ciclos** no garantizan la cola; caché de SO caliente; ciclos back-to-back (refresh) mantienen cachés más calientes que ciclos separados 10 s — S4-C lo cubre solo informativamente.
3. **Una máquina, un SO (macOS 27.0.1), Python 3.15.2**; sin Linux ni otros navegadores.
4. **Fixtures sintéticos**; ningún producto real; sin «hallazgos ambiguos» ni refs de reinicio salvo los del generador.
5. **Generador no verificable contra el usado en F3/F5** si `/private/tmp/dsdd-visual-f5/build.py` ya no existe (D9).
6. **El observador externo añade carga** (sondeo cada 20 ms) y su resolución es ~20 ms; se declara y se compara con `last_cycle.duration_ms`.
7. **`sandbox-exec`** está deprecado; puede no funcionar: A26 quedaría parcial.
8. **A4 con n = 3** y un solo modelo es un indicio, no una prueba general.
9. **F6 no corrige**: un defecto de producto deja un criterio en rojo hasta una enmienda; el informe es honesto aunque sea poco favorable.
10. **G1 tarda ≈ 8 min y compite por CPU**: nunca coincide con S4/S5.
11. **Verificaciones de DSDD heredadas sin auditar**: que G1/G2 pasen no valida F2/F3; la auditoría final lo decide.
12. Un fixture con 40 tareas no estresa **escala**; 2 × 50 se publica sin exigir.

## 10. Criterios de aceptación de esta fase (F6-Ax, con comando o procedimiento)

| ID | Criterio | Verificación | Resultado esperado de la **fase** |
|---|---|---|---|
| F6-A1 | G1, G2, G3 completos en verde sobre pin y visor identificado por manifiesto | S2, S3, S11 | exit 0, 0 fallos/saltos, IDs comparados; si falta S11 → `no verificado` |
| F6-A2 | Medición de §3.4 completa y publicada | S4 | `.jsonl` crudo, estadísticas D7 por sesión y combinadas, condiciones |
| F6-A3 | Instalación `uv` limpia y `--offline` | S10 | partes sin red ejecutadas; la fría solo con autorización |
| F6-A4 | Agente sin contexto con E13/E14/E15 | S9 | transcripciones y juicio contra la clave previa |
| F6-A5 | A1–A27 con estado y evidencia | S13 | tabla completa, sin celdas vacías |
| F6-A6 | Ningún «cumple» sin evidencia enlazada | S13 | comprobación mecánica: cada enlace del informe existe en el manifiesto |
| F6-A7 | Solo lectura de la propia fase (R1) | S0/S13 | huellas antes/después iguales salvo escrituras permitidas |
| F6-A8 | Sin atribución a IA | S13 | búsqueda sin coincidencias |
