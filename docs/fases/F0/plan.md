# F0 · Línea base, fixtures y spikes — plan detallado (v1)

**Fase:** F0 del [plan v4](../../plan-dsdd-visual.md) (§12.6). **Fecha del detalle:** 5 de diciembre de 2026.
**Estado:** detallado; **sin implementar ni validar**. Redactado por Claude (paso 1 del bucle de §12.2). Lo implementa Codex (paso 3) y lo valida OpenCode (paso 4); no se emite OK hasta que exista un informe de validación con evidencia (§12.3).
**Cambios de DSDD en esta fase:** ninguno. **Commits:** no son necesarios (ver §9, «ancla de validación»).

---

## 1. Propósito y qué debe dejar F0

F0 no añade producto. Deja **medido y reproducible** lo que las fases siguientes necesitan para no trabajar a ciegas:

1. Una **línea base** de la suite completa de DSDD en una worktree limpia (para distinguir regresiones de fallos preexistentes en F1–F3).
2. Un **generador de fixtures** reproducible que alcanza la mezcla de E19 (incluidas 3–4 tasks en `implementing`), que el resto de fases reutiliza.
3. **Hechos verificados** sobre detección de producto (S4), estados de `deliver` (S5), lecturas concurrentes (S6), asociación de agentes (S7), arranque en frío de `uv` y la apertura/inspección de una pestaña de Orca (S1 automatizado).
4. Un **protocolo manual** para lo que solo puede ver el usuario y un `hallazgos-para-F1.md` que ajusta el detalle de F1.

---

## 2. Autorización, restricciones y decisiones libres

### 2.1 Autorización vigente

El usuario autorizó expresamente ejecutar los ciclos secuenciales y **no exige nueva aprobación** para empezar F0 ni para ramas, worktrees y trabajo reversible; tampoco impone un tope de iteraciones KO (comunicado por el coordinador, 5-dic-2026; el plan lo recoge en §12.4 y §16). **No cubre:** integrar nada en el `main` de DSDD, acciones irreversibles, ni sustituir la evidencia del entorno del usuario (§11).

### 2.2 Restricciones realmente necesarias

| # | Restricción | Motivo |
|---|---|---|
| R1 | **No modificar** el árbol de trabajo de DSDD `main` (`/Users/igoribanez/Documents/Personal/DSDD`), tampoco sus ficheros sin seguimiento (`docs/data-model-consolidation-plan.md`, directorio `dsdd/`), ni la worktree `~/orca/workspaces/DSDD/DSDD-2` (rama `simplify-audit`, con `docs/workflow.md` y `reference/roles.md` modificados y `docs/skills-roles-model.md` sin seguimiento), ni las ramas existentes (`main`, `DSDD-2`, `simplify-audit`, `origin/main`). | Es trabajo del usuario sin commitear. |
| R2 | **No cambiar ningún fichero versionado de DSDD** en F0 (la worktree de línea base es solo lectura). | F0 es medición; el código de DSDD empieza en F1. |
| R3 | **No tocar el estado real** `~/.local/state/dsdd` (contiene `products.json` con FitOS, 2 operaciones, `attempts/`, `locks/`, `worktrees/`), la caché real `~/.cache/dsdd`, ni productos reales (FitOS). Todo fixture usa `--state-dir`/`DSDD_STATE_DIR` temporales. | Datos reales del usuario. |
| R4 | **Ninguna atribución a IA** en ficheros, informes ni mensajes de commit (autoría del usuario). | Regla del usuario. |
| R5 | **Sin aprobación sin evidencia:** todo criterio sin evidencia enlazada consta como `NO VERIFICADO`; lo que depende del usuario, como `PENDIENTE-USUARIO`. | Plan §12.3. |
| R6 | Los efectos fuera de los repos deben ser **reversibles y estar registrados** (worktree nueva, ficheros en `/tmp/dsdd-suite-resources-<uid>`, pestaña de Orca). | Preservar el entorno del usuario. |
| R7 | **No debilitar ni saltar pruebas** de DSDD para que pasen; no «arreglar» fallos preexistentes. | Línea base honesta. |

### 2.3 Decisiones técnicas que Codex resuelve sin consultar

Lenguaje y estructura internos del generador (Python con biblioteca estándar y el propio `dsdd`), nombres de ficheros bajo `fixtures/` y `tools/`, interfaz de línea de comandos del generador, cómo alcanzar cada estado (con las pistas de §5), formato de la evidencia, puertos, orden de ejecución, dónde crear el scratch, cuántas repeticiones por encima de los mínimos, herramienta de normalización, cómo instrumentar el arnés de S6, y cualquier ajuste menor del procedimiento si el comando exacto de este documento no funciona (registrándolo como desviación).

### 2.4 Cuándo escalar al usuario

Solo ante: bloqueo real de entorno (permiso denegado, Orca o su CLI no disponibles, sin red donde se necesita), contradicción entre criterios que Claude no pueda resolver, o una acción irreversible o no cubierta por la autorización. **No** se escala por dudas técnicas ni por iteraciones KO.

---

## 3. Contexto verificado (lectura de solo lectura, 5-dic-2026)

| Hecho | Evidencia |
|---|---|
| DSDD `main` en `8b2a58b5ae3cf92352866833d7c455b54770070e` (= `origin/main`), sin stash | `git -C DSDD log -1`, `git branch -a -vv` |
| Estado del árbol principal: `?? docs/data-model-consolidation-plan.md`, `?? dsdd/`; ningún fichero versionado modificado | `git -C DSDD status --short --branch` |
| Ramas: `main`, `DSDD-2` (`11687c1`), `simplify-audit` (`8b2a58b`, worktree `~/orca/workspaces/DSDD/DSDD-2`), `remotes/origin/main`. **Los nombres nuevos no deben coincidir con ninguno.** | `git branch -a -vv` |
| Dos worktrees registradas: `DSDD` (main) y `DSDD-2` | `git worktree list --porcelain` |
| La worktree `DSDD-2` tiene cambios sin commitear (2 versionados modificados + 1 sin seguimiento) | `git -C ~/orca/workspaces/DSDD/DSDD-2 status --short` |
| `DSDD/dsdd/` es un **repositorio Git anidado** y sin seguimiento (1 commit `7381028`, ramas `main` y `DSDD`, una worktree propia en `~/orca/workspaces/dsdd/DSDD`); no pertenece a `8b2a58b`, así que una worktree creada desde ese commit no lo incluye | `ls -la DSDD/dsdd`, `git -C DSDD/dsdd worktree list` |
| Intérprete de DSDD: `DSDD/.venv/bin/python` = Python 3.15.2, PyYAML 6.0.3; el `.pth` editable apunta a `DSDD/src` del **árbol principal**, por lo que hay que **comprobar** qué `dsdd` se importa cuando se usa `PYTHONPATH=<worktree>/src` | `.venv/lib/python3*/site-packages/__editable__.delta_sdd_multirepo-0.1.0.pth` |
| `uv 0.13.8`; `python3` del sistema 3.15.2 | `uv --version`, `python3 --version` |
| Suite: `unittest`, 25 ficheros `tests/test_*.py`; comando documentado `PYTHONPATH=src python -m unittest discover -s tests -v` | `README.md:24-27`, `ls tests/test_*.py` |
| Variables que desvían escrituras de DSDD: `DSDD_STATE_DIR` (`storage.py:114-115`), `DSDD_HOOK_STATE` (`hooks.py:89-91`; por defecto `~/.cache/dsdd/hooks`), `DSDD_ROOT` (`version.py:13`). **No se desvía** `/tmp/dsdd-suite-resources-<uid>` (ruta literal, `storage.py:178`), que ya existe con 365 entradas | `grep` en `src/dsdd` |
| Estado real: `~/.local/state/dsdd/{attempts,locks,operations,products.json,worktrees}`; `~/.cache/dsdd` existe | `ls` |
| Cómo se llega a `implementing`: un plan con **≥ 2 fases** y `implement --phase <id>` completa solo esa fase y deja `state: implementing` con `completed_phases` parcial (`tasks.py:768-791`, `tasks.py:856-861`); un hallazgo bloqueante con `phase` impide esa fase (`tasks.py:775-780`) | lectura de `tasks.py` |
| Cómo se cancela una task: `state: cancelled` en el acuerdo, vía `propose review --reason …` (`proposals.py:112-116`); los dependientes de una cancelada quedan bloqueados (`data-model.md` §4.7.4) | lectura de `proposals.py` y del modelo |
| CLI de Orca disponible: `tab create/list/close/switch`, `goto`, `viewport`, `scroll` (`up|down|left|right`), `eval`, `snapshot`, `screenshot`, `console`; `tab list` devolvía `[]`; agentes instalados: `claude`, `codex`, `opencode`, `aider` | `orca <cmd> --help`, `orca agent installed` |
| Material previo reutilizable: `evidence/perf-spike/{build_fixture.py,measure.py,profile_status.py,replay_parallel.py}`, `evidence/status-probe/probe.py` | `docs/evidence/` |

Estos hechos pueden cambiar: **Codex los reconfirma al empezar (W0)** y registra cualquier diferencia.

---

## 4. Entorno, variables y rutas

```sh
DSDD_MAIN=/Users/igoribanez/Documents/Personal/DSDD
VISUAL=/Users/igoribanez/Documents/Personal/DSDD-Visual
BASE_SHA=8b2a58b5ae3cf92352866833d7c455b54770070e
F0_WT=/Users/igoribanez/orca/workspaces/DSDD/visual-f0-baseline   # worktree detached, solo lectura
F0_SCRATCH=/private/tmp/dsdd-visual-f0                            # fixtures y resultados voluminosos; fuera de los repos
PY=$DSDD_MAIN/.venv/bin/python                                    # intérprete con PyYAML; ver W1.3
```

Entorno de **toda** ejecución de DSDD en F0:

```sh
env DSDD_STATE_DIR=$F0_SCRATCH/state-<ctx> DSDD_HOOK_STATE=$F0_SCRATCH/hooks-<ctx> \
    TMPDIR=$F0_SCRATCH/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$F0_WT/src <comando>
```

No se redefine `HOME` (para conservar la configuración global de Git que algunas pruebas pueden esperar); el estado real se protege con las huellas de W0/W9. Si una prueba falla **solo** por falta de identidad Git global, se registra y se repite con `GIT_CONFIG_GLOBAL=<fichero temporal con identidad de fixture>`; no con el `HOME` real modificado.

`$F0_SCRATCH` se conserva hasta que termine la validación (el validador puede reutilizarlo en lectura, pero **debe reconstruir** los fixtures por su cuenta para F0-A2).

---

## 5. Procedimientos

Orden: **W0 → W1 → W2 → W3 → W4 → W5 → W6 → W7 → W8 → W9**. W1 y W2 tienen tiempos largos (suite completa y construcción del fixture E19): ejecutarlos en segundo plano con registro a fichero y sondear, no en una llamada que supere el tiempo de la herramienta. Las ejecuciones de suite **no se paralelizan** (comparten `/tmp/dsdd-suite-resources-<uid>` y CPU).

### W0 · Admisión y huellas «antes»

1. Reconfirmar los hechos de §3 y anotar diferencias en `evidencia/entorno/antes.txt`.
2. Registrar **huellas** (guardar el método para repetirlas igual en W9):
   - Árbol principal de DSDD: `git -C $DSDD_MAIN rev-parse HEAD`; `git -C $DSDD_MAIN status --porcelain=v1 --untracked-files=all -z | shasum -a 256`; ramas y worktrees (`git branch -a -vv`, `git worktree list --porcelain`) y su hash.
   - Worktree `DSDD-2`: `git status --porcelain=v1 --untracked-files=all -z | shasum -a 256` **y** `shasum` del contenido de los tres ficheros modificados o nuevos (solo lectura).
   - Estado real: lista ordenada de (ruta relativa, tamaño, `mtime_ns`) de **todos** los ficheros de `~/.local/state/dsdd` y de `~/.cache/dsdd`, hash y nº de ficheros.
   - `/tmp/dsdd-suite-resources-<uid>`: nº de entradas (esperado: aumenta con la suite; se registra, no se exige constante).
   - Versiones: `git --version`, `uv --version`, `$PY --version`, `$PY -c "import yaml;print(yaml.__version__)"`, `sw_vers`, `sysctl -n machdep.cpu.brand_string hw.ncpu`, versión de Orca (`orca status --json`), `orca agent installed --json`.
3. Crear `docs/fases/F0/evidencia/{entorno,baseline,generador,s4,s5,s6,s7,uv,s1}/`.

### W1 · Worktree limpia y línea base de la suite (G1) — F0-A1

1. **Crear la worktree** (reversible; añade una entrada administrativa en `.git/worktrees` de DSDD):
   `git -C $DSDD_MAIN worktree add --detach $F0_WT $BASE_SHA`.
   Comprobar que `git -C $F0_WT status --short` está vacío y que `HEAD` = `BASE_SHA`.
2. **No** crear ramas en F0. (Las ramas de trabajo de DSDD nacen en F1; deberán evitar los nombres de §3.)
3. **Comprobar qué `dsdd` se importa**: `env PYTHONPATH=$F0_WT/src $PY -c "import dsdd,sys;print(dsdd.__file__)"` debe imprimir una ruta bajo `$F0_WT/src`. Si imprime el árbol principal, **corregirlo sin tocar el principal** (p. ej. un entorno virtual propio en `$F0_SCRATCH` creado con `uv venv` e instalando `PyYAML==6.0.3`, usado como `$PY`) y registrar la solución. Guardar la salida.
4. **Ejecutar la suite completa** (dos veces, una tras otra), cada una en segundo plano, con límite de reloj de 90 minutos (si se supera, matar el grupo de procesos y registrarlo como hallazgo):
   `cd $F0_WT && env <entorno de §4> $PY -m unittest discover -s tests -v > $VISUAL/docs/fases/F0/evidencia/baseline/g1-runN.txt 2>&1; echo $? > …/g1-runN.exit`
5. **Extraer** por ejecución: código de salida; línea `Ran N tests in X s`; `OK` o `FAILED (failures=…, errors=…, skipped=…)`; ID (`test_x (modulo.Clase.test_x)`) de cada fallo, error y salto (con motivo si lo hay); duración. Escribir `baseline/resumen.json` con ambas ejecuciones, entorno (versiones de §W0, variables usadas, `BASE_SHA`) y la **comparación** entre ejecuciones (conjunto de IDs con resultado distinto = intermitentes).
6. Si hay fallos o errores: **no corregirlos** (R2, R7); clasificarlos como «preexistente» y, si son intermitentes, relanzar solo esos tests ≥ 3 veces para caracterizarlos.
7. Reportar también el tiempo de la suite: dato necesario para planificar la validación (G1 se repetirá en cada fase de DSDD).

### W2 · Generador de fixtures reproducible — F0-A2, F0-A3

**Ubicación (repo del visor):** `fixtures/` (más `tools/` si hace falta). Sin commits.

**Contrato del generador** (los nombres exactos los decide Codex):

- Entrada: ruta del checkout de DSDD a usar (`$F0_WT`), directorio de salida **bajo `$F0_SCRATCH`**, preset y parámetros. Se **niega** a escribir si la salida está dentro de `$DSDD_MAIN`, de `$VISUAL`, de `~/.local/state` o en un producto real, o si ya existe (salvo bandera explícita y solo bajo `$F0_SCRATCH`).
- Salida: `OUT/{docs,server,client,state}` (repos Git independientes y estado aislado), `OUT/fixture.json` (preset, parámetros, `BASE_SHA`, SHAs de las ramas de integración, y el bloque `expected` con los conteos que `status` debe mostrar) y `OUT/build.log`. Código de salida ≠ 0 si algo falla.
- **Aislamiento y determinismo:** entorno saneado (`GIT_CONFIG_GLOBAL` y `GIT_CONFIG_SYSTEM` a ficheros de fixture o `/dev/null`, identidad de commit fija, `GIT_AUTHOR_DATE`/`GIT_COMMITTER_DATE` fijas, `PYTHONDONTWRITEBYTECODE=1`); `--state-dir` siempre explícito; el generador no lee ni escribe el estado real.
- **Conducción del harness:** invocar `dsdd.cli.main([...])` en proceso (importando `dsdd` desde `$F0_WT/src`) o el script `workflow.py` como subproceso; **no** importar los ficheros de `tests/` de DSDD (acoplamiento frágil). Resolver los `waiting-role` con un manejador propio determinista que cree código real, informes JUnit para las suites y las revisiones de plan que exige DSDD (la lógica de referencia está en `tests/test_workflow.py`, `agent()`, y en `evidence/perf-spike/build_fixture.py`; se reimplementa, no se importa).
- **Dimensiones parametrizables:** nº de proposals; tasks por proposal (IDs `T00`–`T99`, `proposals.py:18`); tasks por estado (`pending`, `planning`, `draft`, `planned`, `implementing`, `implemented`, `integrated`, `cancelled`); dependencias; hallazgos (de task, de fase, bloqueantes, cerrados por decisión; ambiguos si es factible); sprints explícitos (con tasks de varios repos) o implícito; operaciones (pregunta pendiente, rol pendiente, bloqueada; interrumpida solo de forma sintética y marcada así); borradores; nº de refs.
- **Presets mínimos de F0:** `e19` (obligatorio) y `small` (3–6 tasks, para S4–S6). El resto de presets de §11 del plan los añaden las fases de DSDD que los necesiten.

**Preset `e19` (mínimos que `fixture.json.expected` debe cumplir y `verify` comprobar sobre `status --json`):**

| Elemento | Requisito |
|---|---|
| Proposals / tasks | 2 proposals (p. ej. `alpha`, `beta`) × 20 tasks = **40 tasks**; repos `server` (API) y `client` (Device), ambos con suite propia (los dos pueden implementar tasks) |
| `implementing` | **3 ó 4** tasks |
| `integrated` / `implemented` / `planned` | ≥ 1 de cada |
| `cancelled` | ≥ 1 (vía revisión de proposal con `reason`) |
| Dependencias | ≥ 4 tasks `pending` con dependencia no cumplida |
| Hallazgos | ≥ 1 **bloqueante con `phase`** sobre una task en `implementing` (fase aún no implementada); ≥ 1 hallazgo cerrado por decisión de revisión, si es factible |
| Sprints | `alpha` con ≥ 2 sprints explícitos que mezclen `server` y `client`; `beta` implícito |
| Resto | `pending` |

**Pistas técnicas** (comprobadas en el código; si no funcionan, documentar y proponer alternativa en `generador/limites.md`):

- `implementing`: plan con ≥ 2 fases + `implement <proposal> <task> <repo> --phase <primera fase>` → `implementing`, `completed_phases` parcial (`tasks.py:768-791,856-861`). El hallazgo de fase: `finding <proposal> <task> <repo> --summary … --evidence … --blocking --phase <fase pendiente>` (`cli.py` define `--phase`).
- `integrated`: `integrate … ` devuelve un token de aprobación (`approval`) y se repite con `--approve <token>` (`tasks.py:1007-1014`); requiere la task `implemented` y respeta el orden de dependencias.
- `cancelled`: `propose review <ref> --reason … --file <acuerdo con state: cancelled en la task>`; las que dependan de ella quedan bloqueadas.
- Tiempo: el spike tardó 171 s en 4 `plan`+`implement` con 2×50; `e19` hará ~10–12 operaciones largas; ejecutar en segundo plano.

**Normalizador** (`fixtures/normalize_status.py` o similar): reemplaza SHAs de 40 hex por `<sha:N>` por orden de aparición; marcas de tiempo ISO por `<ts>`; IDs de operación (16 hex) y UUID por `<id:N>` por orden de aparición; rutas absolutas del fixture por `<root>`; conserva el orden de las listas. Documentar las reglas.

**Verificador** (`fixtures/verify_fixture.py`): ejecuta `workflow.py --root OUT/docs --state-dir OUT/state --json status` (con el entorno de §4), calcula el resumen (conteos por estado, nº de proposals y tasks, hallazgos, sprints) y lo compara con `expected`; sale ≠ 0 si difiere.

**Reproducibilidad:** construir `e19` **dos veces** en directorios distintos y comparar los `status` normalizados (`diff` vacío). Registrar duración de cada construcción y, como dato adicional (no criterio), la duración de un `status` sobre `e19`.

### W3 · S4 — Detección de producto y del harness — F0-A4

Sobre el fixture `small` (y copias), ejecutar `workflow.py … status --json` **sin `--root`** con `DSDD_STATE_DIR` aislado, variando el directorio actual y el registro (`products.json`, `product-branches.json`):

| Caso | cwd | Registro | Qué se observa |
|---|---|---|---|
| a | repo `docs` | registrado | producto detectado |
| b | repo `server` | registrado | detectado o no |
| c | carpeta común sin Git (padre de los repos) | registrado | detectado o no |
| d | carpeta común sin Git | **estado nuevo** (sin registro) | error y su texto |
| e | repo `docs` | estado nuevo | detectado por `product.yaml` directo |
| f | dos productos bajo el mismo padre | cualquiera | error de varios candidatos (texto) |
| g | sin ningún producto | — | error (texto) |
| h | `product.yaml` en el árbol de trabajo pero **no** en la rama de integración | — | qué lee DSDD (rama o árbol) |
| i | `--root` explícito en todos los anteriores | — | comportamiento |

**Localización del harness:** crear en el fixture (no en un producto real) `.claude/skills/dsdd-status` y `.agents/skills/dsdd-status` como enlaces simbólicos a `$F0_WT/skills/dsdd-status`; comprobar si resolver el enlace permite deducir el checkout de DSDD (`resolve()` → subir dos niveles). Probar también `DSDD_ROOT`.

Entregable: `s4/informe.md` con la tabla (caso, comando exacto, código de salida, salida recortada), la **regla de detección propuesta para el visor** (qué busca en el cwd y cuántos niveles) y la regla de localización del harness, con sus límites. El caso del **producto real** del usuario queda marcado `PENDIENTE-USUARIO`.

### W4 · S5 — Qué deja `deliver` bloqueado — F0-A4

Construir (preset aparte o `small` ampliado) un producto con **una proposal y una task `integrated`** siguiendo el flujo de `tests/test_workflow.py` hasta delivery (suite automatizada en el repo `server`; sin puntos manuales). Después:

1. `deliver <release> --propose <ref> --preview --json` (solo lectura): guardar salida.
2. `deliver <release> --propose <ref> --json` **sin** `--confirm`: guardar salida, código de salida, **registro de operación** completo (`<state>/operations/<id>.json`: `state`, `blocker`, `args`, `updated`), y la salida de `status --json` inmediatamente después (sección `operations`).
3. Con el token de selección, `--confirm`, hasta llegar a la confirmación de cierre **sin** confirmarla; repetir el registro y `status`.

Entregable: `s5/informe.md` que **solo describe** (no se cambia DSDD): textos exactos de cada bloqueo (esperados: `deliver.py:991-992` y `1009-1011`), estado persistido, qué ve `status`, y qué distingue (o no) los tipos de bloqueo sin parsear texto.

### W5 · S6 — Lectura concurrente con mutación — F0-A4

Objetivo: medir **qué hace hoy `status`** cuando el estado cambia mientras lee, para dimensionar F3.

**Arnés (en proceso, determinista):** sobre una copia fresca del fixture `small` por intento, medir primero el nº total de llamadas `git.run` de un `status` limpio; envolver `git.run` para disparar **una** mutación al alcanzar la llamada nº *k*, barriendo *k* de 1 a total. Para cada intento calcular `R_antes` (status sobre el estado inicial), `R_después` (status sobre el estado mutado) y `R_obs` (status durante el barrido), todos normalizados, y clasificar: `idéntico-antes`, `idéntico-después`, **`mixto`** (ninguno de los dos), `error` (excepción o código ≠ 0, con su mensaje).

**Casos** (cada uno con **N ≥ 50 intentos**, repartidos entre los valores de *k*; si el total de llamadas < 50, repetir el barrido completo):

| Caso | Mutación (con comandos reales del harness donde sea posible) |
|---|---|
| C1 | Avanzar la **rama de integración configurada** de un repo con el checkout (HEAD) en **otra rama** (p. ej. `integrate --approve` de una task `implemented`) |
| C2 | Crear el ref de task de una task `pending` (`plan`) |
| C3 | Borrar o mover un ref de task (sintético; marcar así) |
| C4 | Escribir, sustituir, truncar (JSON parcial) y borrar un registro de `operations/` |
| C5 | Añadir un hallazgo bloqueante nuevo (`finding`) |
| C6 | (Complementario, no determinista) `status` como subproceso mientras otro proceso realiza una mutación con retardo aleatorio, N ≥ 50 |

Entregable: `s6/informe.md` con la tabla por caso (conteo y tasa de cada clasificación, mensajes de error distintos, ejemplos de diferencias), el código del arnés bajo `tools/` o `fixtures/`, resultados crudos (`s6/resultados.jsonl`) y **recomendaciones para F3**: qué casos detectaría una huella con rama de integración y SHA fijados, qué no (ABA, escritura entre lecturas), y qué ganchos necesita la prueba de barrera. Las rutas de estado de borradores se documentan para F3 aunque `status` no las lea.

### W6 · S7 — Asociación agente↔task (≤ 1 jornada) — F0-A4

Solo lectura y **sin leer contenido de conversaciones**:

1. `orca agent list --json`, `orca agent show <id> --json` y `orca terminal list --json`: inventariar los campos disponibles (ya vistos: tipo, estado, workspace, `worktreeId`, título, último mensaje, `updatedAt`; no hay cwd ni task).
2. Metadatos locales de sesiones de Claude, Codex y OpenCode (nombres de directorio, `mtime`, y como máximo los campos `cwd`/`sessionId`/marca de tiempo extraídos con un analizador que **no imprima otros campos**): ¿se puede saber en qué directorio trabaja una sesión?
3. Con el fixture, comprobar la hipótesis: la worktree de una task de DSDD vive en `<state>/tasks/<claveProducto>/<proposal>/<task>/<repo>` (resultado de `plan`/`implement`); una sesión asociada **deterministamente** a esa task tendría ese `cwd`.
4. **Veredicto** con criterio explícito: la asociación es «fiable» solo si es **inyectiva y determinista** (una sesión ↔ una task) con datos que DSDD u Orca registran, sin heurística de texto.

Entregable: `s7/informe.md` con los campos, límites, veredicto y, si aplica, la señal de nivel workspace disponible dentro de Orca.

### W7 · Arranque en frío de `uv run --script` — F0-A5

Con `UV_CACHE_DIR=$F0_SCRATCH/uvcache` (vacío) y `PYTHONDONTWRITEBYTECODE=1`:

1. `uv run --script --offline $F0_WT/scripts/workflow.py --help` con caché **vacía** (esperado: fallo; guardar el mensaje).
2. La misma orden **con red** (calienta la caché; tiempo y salida).
3. La orden `--offline` con caché caliente (5 repeticiones: tiempos).
4. La orden sin `--offline` en caliente (5 repeticiones).
5. Comprobar que no se crean `__pycache__` en `$F0_WT` (`git status --short` y `find`).

Si no hay red, registrarlo como bloqueo de entorno y los pasos 2–4 como `NO VERIFICADO`. Entregable: `uv/informe.md` con tiempos (mediana y rango) y salidas.

### W8 · S1 automatizado con la CLI de Orca — F0-A6

1. Crear una **página estática** `fixtures/s1/board.html` (sin recursos externos) con: contenedor del tablero con `overflow:auto` y altura de ventana; ≥ 7 columnas de ancho mínimo ~160 px; ≥ 3 filas de lane con ≥ 8 tarjetas por celda; cabecera de columnas `position:sticky; top:0` y primera columna `position:sticky; left:0`; y sin desbordamiento del documento fuera del contenedor.
2. Servirla en `127.0.0.1` con un servidor local (p. ej. `python3 -m http.server --bind 127.0.0.1 <puerto libre>`), registrando el PID y deteniéndolo al terminar.
3. Con la CLI de Orca (la guía: `orca skills get orca-cli --reference references/browser.md`; comprobar `--help` de cada orden): `orca tab create --url http://127.0.0.1:<puerto>/board.html --json` (anotar el identificador de página y usar `--page` o `--worktree` según acepte la CLI).
4. Para **cada** ancho `W ∈ {600, 900, 1400}` (alto 800): `orca viewport --width W --height 800 --json`; con `orca eval` obtener y guardar `{innerWidth, scrollWidth, clientWidth, scrollHeight, clientHeight, documentScrollWidth}` del contenedor; `orca scroll --direction right --amount 400` y `--direction down --amount 400` (o `container.scrollBy` por `eval` si `scroll` desplaza la ventana y no el contenedor: **registrar cuál de las dos cosas hace la CLI**); medir `scrollLeft`/`scrollTop` tras cada desplazamiento; comprobar con `getBoundingClientRect()` que la cabecera sigue en la parte superior del contenedor y la primera columna en su borde izquierdo tras desplazar; `orca screenshot`; `orca console --limit 50` (sin errores).
5. Cerrar la pestaña (`orca tab close …`) y detener el servidor. Anotar que se abrió una pestaña visible en el Orca del usuario.
6. **Protocolo manual** `s1/protocolo-manual.md` para el usuario: versión de Orca; cómo abrir la URL en una pestaña junto a un agente; cómo medir el ancho real del panel (px y % de pantalla) y comprobar ≥ 50 %; gesto de trackpad horizontal y vertical (qué observar); apariencia y legibilidad; persistencia tras reiniciar Orca (opcional); formato de respuesta y captura. Estado inicial de cada punto: `PENDIENTE-USUARIO`.

Entregable: `s1/informe.md` con comandos, salidas, mediciones por ancho y límites de la CLI (qué no puede automatizarse: gesto real de trackpad, ancho de panel real, juicio visual).

### W9 · Cierre, huellas «después» y manifiesto — F0-A7, F0-A8, F0-A9

1. Repetir las huellas de W0 con el **mismo método** y comparar: árbol principal de DSDD y `DSDD-2` idénticos; estado y caché reales idénticos; anotar el crecimiento de `/tmp/dsdd-suite-resources-<uid>`.
2. Confirmar que en DSDD **no cambió ningún fichero versionado**: `git -C $F0_WT status --short` vacío y `git -C $F0_WT diff --stat` vacío; y que `git -C $DSDD_MAIN worktree list` solo añade `$F0_WT`.
3. Escribir `docs/fases/F0/hallazgos-para-F1.md`: implicaciones de cada resultado para el detalle de F1 (por ejemplo, fallos preexistentes de G1 que F1 no debe confundir con regresiones, forma de alcanzar `implementing`, regla de detección, estados de `deliver`, anomalías de S6 que F3 debe cubrir, límites de la CLI de Orca para F5).
4. Generar `docs/fases/F0/evidencia/manifiesto-sha256.txt`: `shasum -a 256` de **cada entregable** (todo lo creado en `fixtures/`, `tools/` y `docs/fases/F0/`, salvo el propio manifiesto).
5. Escribir `docs/fases/F0/informe-implementacion.md` (plantilla en §8.1).

---

## 6. Criterios de aceptación (objetivos y verificables)

Cada criterio se cumple solo con la evidencia indicada. IDs F0-A1 a F0-A7 son los del plan v4 (§12.6) afinados; F0-A8 y F0-A9 se añaden aquí y al plan.

| ID | Criterio | Verificación | Evidencia |
|---|---|---|---|
| **F0-A1** | Línea base de G1 registrada: dos ejecuciones completas de `python -m unittest discover -s tests -v` en `$F0_WT` (HEAD = `BASE_SHA`, árbol limpio) con el entorno de §4; para cada una, código de salida, tests ejecutados/fallidos/con error/saltados, duración, entorno; fallos preexistentes y saltos por ID; intermitentes caracterizados (≥ 3 repeticiones) o ausencia declarada. Se comprobó que `dsdd` se importa desde `$F0_WT/src`. | Releer `g1-run1.txt` y `g1-run2.txt`; los números de `resumen.json` coinciden con las líneas finales de cada fichero; el validador **ejecuta G1 una vez** y compara conjuntos de IDs fallidos | `baseline/g1-run{1,2}.txt`, `.exit`, `resumen.json`, `import-check.txt` |
| **F0-A2** | El generador produce, con los mismos parámetros, dos fixtures `e19` cuyo `status --json` **normalizado** es idéntico (`diff` vacío); la salida a rutas prohibidas es rechazada. | El validador reconstruye `e19` dos veces en su scratch y compara; prueba de rechazo con una ruta dentro de `$DSDD_MAIN` | `generador/diff-normalizado.txt`, `generador/rechazo-ruta.txt`, `build.log` |
| **F0-A3** | Un fixture `e19` muestra en `status --json`: 2 proposals; **40 tasks**; `implementing` ∈ {3, 4}; ≥ 1 `integrated`, ≥ 1 `implemented`, ≥ 1 `planned`, ≥ 1 `cancelled`; ≥ 1 hallazgo bloqueante con `phase` sobre una task `implementing`; ≥ 4 tasks `pending` con bloqueo por dependencia; sprints explícitos con repos mezclados en `alpha` e implícito en `beta`. Lo que no pueda generarse consta en `generador/limites.md` con evidencia y alternativa. | `verify_fixture.py` sale 0 sobre `e19`; el validador cuenta los estados por su cuenta con un script independiente sobre el JSON | `generador/e19-status.json`, `generador/e19-resumen.json`, `limites.md` |
| **F0-A4** | S4, S5, S6 y S7 tienen informe con comandos, salidas, conclusión e implicaciones para F1–F5. **S4:** la tabla de 9 casos completa. **S5:** textos y registros de ambos bloqueos de confirmación y la salida de `status` tras cada uno. **S6:** C1–C5 con N ≥ 50 intentos cada uno y tasas por clasificación; C6 con N ≥ 50; resultados crudos conservados. **S7:** veredicto con el criterio explícito de W6. | Releer informes y datos crudos; el validador **reejecuta** S4 completo, S5 hasta el bloqueo de selección, y una muestra de S6 (al menos C1 y C4 completos) y compara tasas | `s4/`, `s5/`, `s6/`, `s7/` |
| **F0-A5** | Tiempos de `uv run --script` registrados: caché vacía con `--offline` (fallo y mensaje), calentamiento con red, 5 mediciones `--offline` y 5 sin `--offline` en caliente (mediana y rango); sin `__pycache__` nuevos en `$F0_WT`. Sin red: `NO VERIFICADO` documentado. | Releer; el validador repite 3 mediciones en caliente y la de caché vacía con su propio `UV_CACHE_DIR` | `uv/informe.md`, salidas |
| **F0-A6** | S1 automatizado: pestaña creada y navegada con la CLI de Orca; para 600, 900 y 1400 px: `scrollWidth > clientWidth` y `scrollHeight > clientHeight` del contenedor, `scrollLeft > 0` tras desplazar a la derecha y `scrollTop > 0` tras desplazar hacia abajo, cabecera y primera columna fijas tras desplazar (tolerancia ±1 px), sin desbordamiento horizontal del documento, sin errores de consola; capturas guardadas; se documenta si `orca scroll` desplaza el contenedor o la ventana y la alternativa usada. Si algún comando no existe o falla, constancia con su salida. | El validador repite la secuencia para los tres anchos y compara los números | `s1/informe.md`, `s1/mediciones.json`, capturas |
| **F0-A7** | Ningún fichero versionado de DSDD (árbol principal, `DSDD-2` ni `$F0_WT`) ni de productos reales modificado; el repo del visor contiene solo `docs/`, `fixtures/` y, si hace falta, `tools/`; ninguna rama nueva ni commit en DSDD. | Huellas de W0 vs W9; `git status` de cada árbol; `git branch -a -vv` sin ramas nuevas; `git -C $VISUAL status --short` | `entorno/antes.txt`, `entorno/despues.txt`, `entorno/comparacion.txt` |
| **F0-A8** | El estado real (`~/.local/state/dsdd`) y `~/.cache/dsdd` tienen **la misma huella** antes y después; los efectos fuera de los repos están registrados (worktree creada, crecimiento de `/tmp/dsdd-suite-resources-<uid>`, pestaña de Orca abierta y cerrada). | Comparar huellas; el validador las mide por su cuenta al empezar y al terminar su validación | `entorno/comparacion.txt` |
| **F0-A9** | Existen `manifiesto-sha256.txt` (hash de cada entregable), `hallazgos-para-F1.md` e `informe-implementacion.md` con la plantilla de §8.1; el contenido real de cada entregable coincide con el manifiesto. | `shasum -a 256 -c` sobre el manifiesto, antes y después de la validación | `manifiesto-sha256.txt`, `hallazgos-para-F1.md` |

**Entorno del usuario (no bloquea el OK técnico de F0):** el protocolo manual de S1 (ancho real del panel ≥ 50 %, trackpad, apariencia) queda `PENDIENTE-USUARIO`; **debe estar resuelto antes de iniciar F5**. Un producto DSDD real válido para S4 (caso real) también queda `PENDIENTE-USUARIO`. Ninguno de los dos se da por cumplido sin evidencia del usuario.

---

## 7. Estructura de entregables

```
DSDD-Visual/
├── fixtures/                  # generador, normalizador, verificador, s1/board.html, README
├── tools/                     # solo si hace falta (arnés S6, etc.)
└── docs/fases/F0/
    ├── plan.md                         # este documento
    ├── informe-implementacion.md       # Codex
    ├── informe-validacion.md           # OpenCode
    ├── hallazgos-para-F1.md            # Codex
    └── evidencia/
        ├── manifiesto-sha256.txt
        ├── entorno/{antes,despues,comparacion}.txt
        ├── baseline/{g1-run1.txt,g1-run2.txt,*.exit,resumen.json,import-check.txt}
        ├── generador/{e19-status.json,e19-resumen.json,diff-normalizado.txt,rechazo-ruta.txt,limites.md}
        ├── s4/ s5/ s6/ s7/ uv/ s1/    # informe.md + datos crudos + capturas
        └── cierre/ (lo escribe el coordinador al emitir OK: cierre.md)
```

Fuera de los repos: `/private/tmp/dsdd-visual-f0/` (fixtures, estados, cachés de `uv`) y la worktree `~/orca/workspaces/DSDD/visual-f0-baseline`.

---

## 8. Qué recibe cada agente

### 8.1 Codex (implementación)

**Recibe:** este `plan.md`; el [plan v4](../../plan-dsdd-visual.md) (§3.4, §5.7, §11, §12, solo como contexto); `docs/evidence/perf-spike/` y `docs/evidence/status-probe/`; las rutas y variables de §4; los hechos de §3.
**Debe:** ejecutar W0–W9; no ampliar el alcance (sin código de producto ni cambios en DSDD); declarar **toda desviación** (comando que no funcionó y su alternativa, criterio no alcanzable); devolver `bloqueado` con preguntas **solo** ante ambigüedad del plan que impida seguir (no por decisiones técnicas de §2.3).
**Entrega `informe-implementacion.md`** con: resumen; SHA/huellas anteriores y posteriores; lista de ficheros creados (con hash); por cada W: comandos ejecutados, resultados clave y enlace a la evidencia; tabla F0-A1…A9 con «cumple / no cumple / no verificado / pendiente-usuario» y enlace a evidencia; desviaciones; huecos conocidos; efectos fuera de los repos; qué debería comprobar con más cuidado el validador.

### 8.2 OpenCode (validación)

**Recibe:** este `plan.md`; la ruta de `evidencia/manifiesto-sha256.txt`; los repos en el estado entregado; **no** el razonamiento de Codex. **Lee primero** el plan y el código/artefactos, y **solo después** `informe-implementacion.md` para contrastar.
**Debe, en este orden:**
1. Juzgar si el plan es verificable (¿algún criterio no se puede comprobar?); si no, KO «plan defectuoso» (vuelve a Claude).
2. Comprobar el manifiesto (`shasum -a 256 -c`) **antes** de empezar y **al terminar**: debe ser idéntico.
3. Medir sus propias huellas de W0 antes de reejecutar nada y las mismas al terminar.
4. **Reejecutar por su cuenta** según la columna «Verificación» de §6 (G1 una vez; generador ×2 y conteo independiente; S4 completo; S5 hasta el bloqueo de selección; S6 mínimo C1 y C4; uv; S1) en su propio scratch (`/private/tmp/dsdd-visual-f0-val/`), con el mismo entorno de §4. Nada de lo reejecutado puede tocar el estado real ni DSDD.
5. Para cada F0-A*, emitir «cumple / no cumple / no verificado / pendiente-usuario» con evidencia enlazada. `NO VERIFICADO` no equivale a cumple.
6. Registrar hallazgos `F0-Vk-nn` con severidad (crítico/alto/medio/bajo/info) y evidencia; verdad **OK** solo si se cumple la puerta de §12.3 del plan (adaptada en §9).
**No debe:** modificar código, plan ni evidencia de Codex; escribir fuera de `informe-validacion.md` y su scratch; dar OK sin reejecutar.

---

## 9. Ancla de validación y puerta de OK (adaptación de §12.3 a F0)

F0 no necesita commits: en DSDD no se cambia nada y en el repo del visor no hay commits previos. Por eso **el SHA/HEAD de §12.3.3 se sustituye por el manifiesto de hashes**: el OK exige que el manifiesto verificado por OpenCode coincida antes y después de su validación y que ningún entregable difiera de él. Los demás puntos de §12.3 se aplican igual. Si el coordinador prefiere un commit como ancla, el repo del visor puede crear uno con autoría del usuario sin cambiar nada más del procedimiento.

---

## 10. Manejo de fallos específico de F0

| Situación | Tratamiento |
|---|---|
| La suite G1 tiene fallos preexistentes | No se corrigen; se registran por ID y pasan a ser el conjunto «esperado» de F1–F3. |
| La suite G1 es intermitente | Se aísla y repite ≥ 3 veces; se documenta; no se oculta. |
| La suite tarda demasiado o se cuelga | Límite de 90 min por ejecución; se mata el grupo de procesos y se registra como hallazgo con el último test en curso. |
| Un estado del preset no se alcanza (p. ej. `cancelled`) | Se documenta en `limites.md` con el intento y se propone alternativa; el validador juzga si F0-A3 se cumple parcialmente (no cumple, con constancia). |
| `dsdd` se importa desde el árbol principal | Se corrige el entorno sin tocar el principal (§W1.3) y se rehace la línea base. |
| El validador obtiene un resultado distinto (p. ej. tasa distinta en S6, tiempo de `uv`) | Se compara dentro de un margen razonable declarado por el validador; una diferencia cualitativa (fallo vs éxito) es hallazgo alto. |
| Sin red para W7 | Bloqueo de entorno registrado; criterios afectados `NO VERIFICADO`; se escala al usuario solo si es indispensable para continuar. |
| La CLI de Orca no permite una acción de W8 | Constancia con el comando y su salida; alternativa por `eval`; el límite se documenta. |
| KO | Hallazgos `F0-Vk-nn` → Codex (corrección); el validador reverifica los criterios fallidos **y** repite G1 completo. **Sin tope fijo de iteraciones**: se itera mientras cada KO aporte información nueva; ante un hallazgo repetido sin progreso o un fallo de diseño, vuelve a Claude. |
| Desacuerdo Codex–OpenCode | Claude arbitra por los criterios de §6; si no los decide, el usuario. |

---

## 11. Entorno del usuario y límites

| Elemento | Estado |
|---|---|
| Protocolo manual de S1 (panel ≥ 50 %, trackpad, apariencia, persistencia) | `PENDIENTE-USUARIO`; **necesario antes de F5**, no para el OK técnico de F0 |
| Producto DSDD real válido para el caso real de S4 | `PENDIENTE-USUARIO` (no existe hoy: FitOS falla con el manifiesto actual) |
| Red para W7 | Depende del entorno; si falta, `NO VERIFICADO` |
| Visibilidad de la pestaña de Orca durante W8 | Se abre y se cierra una pestaña en el Orca del usuario |
| Integración en `main` de DSDD | Fuera de F0 y de la autorización actual |

**Límites de F0:** fixtures sintéticos construidos con el harness real, una sola máquina (Apple M3 Pro), caché de SO caliente; la línea base y las tasas de S6 describen este entorno y este commit; ninguna cifra de F0 es medición de aceptación (esa es F6).

---

## 12. Salida hacia F1

Al cerrar F0, el coordinador entrega a Claude para detallar F1: `cierre.md`, `baseline/resumen.json`, `hallazgos-para-F1.md`, el generador (`fixtures/`) y los informes S4–S7. F1 **no** se detalla ni inicia hasta que exista el `cierre.md` de F0.

---

## 13. Riesgos de F0

| Riesgo | Mitigación |
|---|---|
| Alcanzar `implementing` o `cancelled` con el harness real resulta complejo | Pistas de §5 (W2); documentar límites y alternativa; es el hallazgo que F1 necesita |
| La suite escribe fuera del estado aislado (`/tmp` locks, caché real) | Huellas antes/después; variables de §4; registro del crecimiento de `/tmp/dsdd-suite-resources-<uid>` |
| `PYTHONPATH` no domina al `.pth` editable y se prueba el código equivocado | Comprobación explícita (W1.3) |
| Medir `status` con la máquina cargada por la suite | Ejecuciones secuenciales; condiciones registradas |
| La worktree de línea base queda como residuo | Se registra; se puede retirar con `git worktree remove` (reversible); F1 puede reutilizarla como base o crear la suya |
| Tiempo total mayor de lo estimado (1,5–3 jornadas) | Cada W es independiente; el tiempo real se registra para reestimar (§12.9 del plan) |
