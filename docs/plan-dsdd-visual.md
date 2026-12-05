# Plan de DSDD-Visual (v4)

**Estado:** v4: integra las decisiones tomadas tras la segunda auditoría ([`auditoria-opencode-v2.md`](auditoria-opencode-v2.md), B-01…B-12, §19), la auditoría de Codex ([`auditoria-codex-v3.md`](auditoria-codex-v3.md), C-01…C-09, §21) y organiza el trabajo en fases ejecutables con bucle Claude → Codex → OpenCode (§12). Registro de cambios en §20. **No se ha implementado nada del producto ni se ha modificado DSDD. El usuario autorizó expresamente ejecutar los ciclos secuenciales (comunicado por el coordinador el 5 de diciembre de 2026; §16, P1); F0 está en detalle ([`fases/F0/plan.md`](fases/F0/plan.md)) y ninguna fase está implementada ni aprobada (§12.7).** Hasta ahora solo se ejecutó un spike de rendimiento exploratorio con fixtures aislados.
**Fecha:** 5 de diciembre de 2026.
**Versiones anteriores:** [`history/plan-dsdd-visual-v1.md`](history/plan-dsdd-visual-v1.md) (4 de diciembre), [`history/plan-dsdd-visual-v2.md`](history/plan-dsdd-visual-v2.md) y [`history/plan-dsdd-visual-v3.md`](history/plan-dsdd-visual-v3.md) (5 de diciembre) y la auditoría v1 [`auditoria-opencode.md`](auditoria-opencode.md). El documento de origen [`dsdd-addon-visual.md`](dsdd-addon-visual.md) se conserva intacto y no es fuente de verdad.
**Harness examinado:** `/Users/igoribanez/Documents/Personal/DSDD`, commit `8b2a58b`, con cambios ajenos sin commitear (`docs/data-model-consolidation-plan.md`, directorio `dsdd/`), versión informada `0.1.0`.
**Evidencia:** [`evidence/status-probe/`](evidence/status-probe/) (sonda funcional) y [`evidence/perf-spike/`](evidence/perf-spike/) (rendimiento, con su README).

---

## 1. Resumen

DSDD-Visual será un monitor local de solo lectura de un producto DSDD, con tablero web. El trabajo se reparte en **dos piezas**:

1. **Un comando nuevo en DSDD** (Python) que emite una instantánea JSON completa para monitorización, con contrato interno experimental y versionado, lecturas con comprobación de coherencia y reintentos limitados, y respuestas parciales con errores estructurados. DSDD interpreta sus propias fuentes internas (borradores, registros de operaciones, fases, hallazgos).
2. **El visor DSDD-Visual** (repo independiente): consume esa instantánea, mantiene la última información válida por componente, y presenta el tablero.

Razón principal, medida en el spike exploratorio (§3): **`workflow.py status` actual tarda 82,6 s en un fixture sintético de 2 proposals × 20 tasks** y 479 s con 2 × 50, por un coste cuadrático en `proposals.findings`. Con los resultados del spike (y la comprobación del auditor), un comando nuevo que calcule los hallazgos una vez por proposal y deduplique las lecturas de git puede quedar en **~3,6–4,4 s** (7,1–8,1 s si solo se arregla `findings`) y **~0,6 s** sumando concurrencia en la parte de git; el objetivo de 10 s parece alcanzable, pero **solo con el comando nuevo (o un arreglo equivalente de `status`)**, no con lo que existe hoy, y **se verificará con una medición de aceptación distinta del spike** (§3.4, A17).

El trabajo se ejecuta en **siete fases secuenciales F0–F6**, cada una con un bucle de detalle (Claude), implementación (Codex) y validación independiente (OpenCode), y solo avanza con un OK respaldado por evidencia (§12). Estimación global: **15–29 jornadas** de trabajo asistido con confianza baja, más 0,5–1 si se hace la optimización opcional de `status` (§5.5, F3b).

---

## 2. Decisiones tomadas por el usuario

| # | Decisión | Efecto en el plan |
|---|---|---|
| U1 | Crear en DSDD un comando Python que emita una instantánea JSON completa. Contrato interno experimental y versionado. Lectura comprobada ante cambios concurrentes, con reintentos limitados. Respuestas parciales con errores estructurados. | §5. El visor no lee el estado interno de DSDD. |
| U2 | Objetivo de ciclo completo de **10 s** para 2 proposals de ~20 tasks, 3 o 4 en ejecución. Medir escala mayor sin convertirla en requisito. | §3.4, criterio A17. |
| U3 | Web local accesible en Orca u otro navegador; instalación nativa; comando manual desde la carpeta del producto; Docker fuera del piloto. | §8, §9. D1 y D2 de la v1 quedan cerradas. |
| U4 | DSDD interpreta fuentes internas fiables (aperturas, esperas, fases, bloqueos). No se modifican aún los flujos para registrar la aprobación de integración. | §5, §14. |
| U5 | Hallazgos bloqueantes de fase: junto a la task y la fase **si se acredita**. | §6.3. |
| U6 | Sin historial ni explicación de reinicios: solo la etapa actual. | §6.9, §14. |
| U7 | Motivos de bloqueo o espera **breves**. Se muestra la **edad** de las esperas **sin umbral de obsolescencia ni clasificación de obsoletas por tiempo**. (La v2 interpretó mal esta decisión e introdujo un umbral; eliminado en la v3.) | §6.2, §6.4. |
| U8 | Sprints con task cancelada reflejan la regla de DSDD y una explicación breve. | §6.6. |
| U9 | Diferenciar etapa y actividad real. Investigación **acotada** de asociación de agentes; no bloquea el piloto si no es fiable. | §6.8, S7. |
| U10 | En lectura parcial, mantener la última información de los componentes inaccesibles indicando su antigüedad; si no se identifica el alcance, conservar la vista anterior. | §7.2. |
| U11 | Orden: primero spike de rendimiento, luego actualizar el plan, luego nueva auditoría. | Cumplido (v2, auditoría v2). |
| U12 | Si falla `findings`: mantener la etapa actualizada y marcar **bloqueos desconocidos**; si tampoco se lee la etapa (`tasks`), preservar la última etapa con su antigüedad. | §5.2, §6.2, §7.2, E17, A20. |
| U13 | Optimizar también `status` **si el cambio es acotado y probado, manteniendo su comportamiento**; si es más amplio, separarlo del piloto. | §5.5. |
| U14 | **No** persistir en el piloto una causa estructurada de confirmación de `deliver`: se muestra un bloqueo genérico con motivo breve. | §5.2, §6.4, §14, E21, A13. |
| U15 | Medir el rendimiento del **ciclo completo** con 2 proposals, 40 tasks y 3–4 en ejecución, con repeticiones suficientes; objetivo p95 ≤ 10 s si es viable; registrar máximo y condiciones; **distinguir esta medición del spike sintético inicial**. | §3.4, A17, E19. |
| U16 | Mostrar la **edad** de las esperas **sin umbral ni clasificación de obsoletas**. | §6.4, A14, E23. |

Se mantienen las decisiones de la v1 que ya estaban acordadas: un producto por instancia, solo lectura, sin acciones desde el visor, sin filtros ni historial, refresco configurable de 10 s por defecto, columnas fijas por etapa, sin resultados de pruebas de deliver, entregas parciales con limitaciones explícitas.

**Decisiones del usuario aún abiertas:** ver §16.

---

## 3. Spike de rendimiento (exploratorio)

Este spike es **exploratorio y sintético**: orienta el diseño, **no es la medición de aceptación** (§3.4). Detalle, comandos, límites y salidas en bruto: [`evidence/perf-spike/README.md`](evidence/perf-spike/README.md).

### 3.1 Resultados

> **Corrección (auditoría v2, B-03):** el fixture del spike tiene 4 tasks fuera de `pending` pero **ninguna en `implementing`** (1 integrada, 1 implementada, 2 planificadas). Lo que el spike llamó «3–4 en ejecución» no lo es. Con la mezcla del auditor (4 en `implementing`) la línea base es 93,0 s con 5.531 llamadas git (266 distintas) y la variante deduplicada 4,44 s; la medición propia del auditor del escenario del spike (2 × 20) dio 83,1 s de mediana (75,6–86,0), 7,1–8,1 s con `findings` una vez, 3,6 s deduplicando y 0,56 s con 8 hilos. Las conclusiones no cambian, pero el presupuesto de diseño sube a **≤ 5 s** y la mezcla exacta del escenario objetivo se fija en E19 (§11) y se vuelve a medir.

| Escenario | Tasks | `status` actual | `findings` una vez por proposal | + caché de `git.run` en el ciclo | Llamadas git distintas con 8 hilos |
|---|---:|---:|---:|---:|---:|
| 2 × 20 (fixture del spike, sin tasks en `implementing`) | 40 | **82,6 s** (5 medidas: 82,3–83,2) | 7,6 s | 3,9 s | 0,5 s |
| 2 × 50 (no requisito) | 100 | **478,8 s** (1 medida) | 17,9 s | 8,4 s | 1,2 s |

Llamadas a git: 5.355 (250 distintas) en 2 × 20; 31.293 (550 distintas) en 2 × 50. En 2 × 20, 82,2 s de 82,6 s son creación de procesos `git` (~15 ms). `proposals.findings` se ejecuta 41 veces y supone ~97 % del tiempo (`proposals.py:357`, llamado desde `tasks.blockers`, `tasks.py:66`). Lecturas complementarias de un monitor (2 `propose.yaml`, 4 `plan.yaml`, 13 registros de operación): 0,32 s. Comprobado: `status` no modificó `.git` ni el estado en ningún caso.

### 3.2 Conclusiones

1. El objetivo de 10 s **no es alcanzable con `status`** (×8 por encima). Sí lo es con un comando que no repita `findings`: **7,6 s** solo con eso (margen escaso), **3,9 s** además deduplicando git, y bastante menos con concurrencia. Presupuesto de diseño (objetivo interno, no criterio de aceptación): ≤ 5 s para `snapshot` en la mezcla de E19, para tener margen frente a lo que el fixture no representa.
2. A 100 tasks la línea base es inviable (8 min), pero con las mismas dos medidas queda en 8,4 s y con hilos en ~1,2 s: la escala mayor se mide y se documenta, no se exige.
3. El coste restante crece linealmente con el número de llamadas git distintas (~5,5 por task + hallazgos); un producto con muchos refs de hallazgos o snapshots de reinicio cuesta más que el fixture.
4. Un arreglo en `status` (memoizar `findings`) es una mejora posible del harness; se trata en §5.5 (condicional: acotada y probada, o separada), y el comando de instantánea **no debe depender de ella**.

### 3.3 Qué no demuestra el spike

Solo fixtures sintéticos con 4 tasks fuera de `pending` y un hallazgo; sin refs de reinicio; una máquina (M3 Pro), SSD, caché caliente; sin `uv run --script` en frío; las variantes optimizadas son experimentos en proceso, **no validan equivalencia semántica** con `status`; 2 × 50 con una sola medida. Ninguno de los productos con `product.yaml` locales sirve como medida real: FitOS falla con el manifiesto actual (`use one platform per product repository`, exit 2) y los `*-quality` pertenecen al proceso anterior.

### 3.4 Medición de aceptación del ciclo completo (distinta del spike)

El spike midió `status` y variantes en proceso sobre un fixture sin tasks en `implementing`. La **medición de aceptación** (se hará en F6 —y la parte de `snapshot` solo en F3—; no existe todavía) será otra:

| Aspecto | Spike exploratorio (hecho) | Medición de aceptación (pendiente) |
|---|---|---|
| Qué se mide | `status` y variantes en proceso, git por separado | **Ciclo completo**, con reloj monotónico desde el lanzamiento del proceso hasta que el estado fusionado es **accesible** en `/api/snapshot`; se distinguen duración del ciclo, intervalo y edad observable en la vista |
| Escenario | 2 × 20 con 1 integrada, 1 implementada, 2 planificadas; 0 en `implementing` | **2 proposals, 40 tasks, 3–4 en `implementing`** más la mezcla de E19 |
| Repeticiones | 5 (1 en 2 × 50) | **≥ 30 ciclos consecutivos por sesión**, en **al menos dos sesiones** separadas; se registran **todos** los intentos, sin descartar ninguno |
| Resultado | medianas y rangos | mediana, **p95 por método nearest-rank (`ceil(0,95·n)`) por sesión y combinado**, **máximo**, nº de ciclos > 10 s y **fallos/timeouts con su denominador** (un ciclo fallido o con timeout cuenta como > 10 s) |
| Condiciones registradas | parcialmente | máquina, SO, commit de DSDD y del visor (checkout **limpio** o `dirty_hash`), caché de SO (caliente), carga, versión de Python/`uv`, **fixture reproducible** (generador, parámetros, repos, dependencias, refs, hallazgos) y resultados crudos guardados |
| Objetivo | orientativo | **p95 ≤ 10 s si es viable**; si no lo es, se declara la frescura real y el motivo |

Las cifras del spike no se citan como resultado de aceptación. Se miden **por separado** y sin ser requisito: contención y reintentos, caché fría y 2 × 50. Los 3,6–4,4 s y 0,6 s del spike son indicios exploratorios, no una previsión garantizada, y dos sesiones de 30 muestras no justifican una garantía general de cola.

---

## 4. Arquitectura

```
estado local de DSDD ──┐
repos (git, solo lectura) ──► DSDD: `snapshot` (Python) ──JSON──► DSDD-Visual: reader ► merge por componente ► servicio HTTP local ► web
                         │       · detección de producto (reutiliza workspace.discover)
                         │       · fuentes: manifiesto, propuestas, status-equivalente, planes,
                         │         hallazgos, operaciones, borradores
                         │       · comprobación de coherencia + reintentos acotados
                         │       · errores estructurados por componente
```

- **DSDD `snapshot`:** subcomando de solo lectura de `workflow.py` (propuesto; decisión menor O1 frente a un script aparte). Sin escrituras, sin IA, sin red. Se desarrolla en el repo DSDD con sus reglas (`AGENTS.md`: fixtures aislados, preservar cambios sin commitear, documentar el contrato en `docs/workflow.md` y el modelo). **Es una modificación del harness decidida por el usuario; no se ejecuta hasta aprobar el plan de implementación.**
- **DSDD-Visual:** repo independiente. Ejecuta el comando con `uv run --script` (o intérprete equivalente), valida la versión del esquema, fusiona, sirve la web. No interpreta formatos internos de DSDD.
- **Optimización opcional de `status`:** fuera de esta arquitectura y condicionada a §5.5.
- **Contrato entre ambos:** la instantánea (§5). Al estar versionado y ser experimental, el visor declara qué versiones soporta y rechaza las demás con un error explicativo.

---

## 5. Instantánea de DSDD (contrato experimental v0)

### 5.1 Invocación y salida

`workflow.py [--root DOCS] [--state-dir S] --json snapshot [--attempts N]`. **El subcomando debe registrarse en `_read_only` y en `_dispatch` de `cli.py`** (`cli.py:134-139`, `cli.py:233-266`); de lo contrario cada ciclo escribiría un registro de operación en el estado (B-07). Código de salida 0 si hay instantánea (aunque parcial), 2/3/4 como el resto del harness si no hay forma de identificar el alcance (producto no encontrado, varios candidatos, manifiesto inválido), con `{"error", "exit_code"}` como hoy. **Un error de programación (excepción inesperada) no se convierte en datos vacíos:** termina con código 4 y error global, distinto de un fallo de lectura de una fuente, que es parcial (§5.7). La detección del producto reutiliza `workspace.discover` (registro, lectura de la rama de integración, error con varios productos), de modo que «arrancar desde la carpeta del producto» funciona como en el resto de DSDD.

### 5.2 Estructura (esbozo; la forma definitiva se fija en F1)

```json
{
  "schema": {"name": "dsdd.snapshot", "version": 0, "experimental": true},
  "generated_at": "...", "duration_ms": 3900,
  "harness": {"version": "0.1.0", "commit": "<sha o null>", "local_changes": true},
  "product": {"name": "...", "root": "...", "actor": "...", "repos": ["server", "client"]},
  "consistency": {"stable": true, "attempts": 1, "fingerprint": "<hash>"},
  "components": {
    "product":    {"ok": true},
    "proposals":  {"ok": true},
    "tasks":      {"ok": true},
    "plans":      {"ok": false, "errors": [{"code": "plan-unreadable", "scope": "alpha/T03/server", "message": "...", "retryable": false}]},
    "findings":   {"ok": true},
    "operations": {"ok": true},
    "drafts":     {"ok": true}
  },
  "proposals": [{"id": "...", "title": "...", "opened": "...", "revision": "...",
                 "sprints": [{"id": "...", "implicit": false, "integrated": 1, "total": 3, "cancelled": 1,
                              "ready_to_test": false, "note": "1 cancelada: DSDD no la cuenta como integrada"}]}],
  "tasks": [{"key": "alpha/T03/server", "proposal": "alpha", "id": "T03", "repo": "server", "title": "...",
             "state": "planned", "commit": "...", "priority": 0, "depends_on": ["T01"], "sprint": "implicit",
             "blockers": [{"kind": "dependency|finding|unclassified", "ref": "T01", "message": "...", "short": "..."}],
             "blockers_incomplete": false,
             "phases": {"total": 3, "completed": ["skeleton"], "ready": ["tests"], "current": null},
             "phase_findings": ["<id>"], "operations": ["<id>"], "action": {"command": "..."}}],
  "findings": [{"id": "...", "summary": "...", "blocking": true, "resolved": false, "phase": "skeleton", "proposal": "alpha",
                "affected": [{"task": "T03", "repo": "server", "accredited": true, "phase_accredited": true}]}],
  "operations": [{"id": "...", "subcommand": "implement", "line": "implement alpha T01 server", "state": "blocked",
                  "kind": "question|role|blocked|interrupted|running",
                  "updated_at": "...", "age_s": 380,
                  "task": {"key": "alpha/T01/server", "accredited": true}, "reason": "...", "short": "..."}],
  "opening": [{"ref": "...", "title": "...", "updated_at": "..."}]
}
```

Reglas:

- **Todo campo derivado de una fuente interna lleva `null` y un error de componente cuando falta**; nunca un valor supuesto.
- **Identidad de la task:** `proposal/id/repo`. **Orden:** hoy `status` ordena las proposals alfabéticamente por ID (`proposals.py:75-79`, `git.py:77-80`), no por `opened` (B-04); `snapshot` emite explícitamente proposals por `opened` y luego ID (DSDD tiene ambos datos), repos en el orden del manifiesto, y tasks por prioridad descendente y orden del documento, con una prueba de fechas invertidas.
- **Fallo de `findings` (B-02):** `findings` es prerrequisito de los bloqueos. Si falla, `components.findings.ok = false` y **todas** las tasks llevan `blockers: null` y `blockers_incomplete: true`, **mientras `state`, `commit`, fases y sprints se emiten actualizados** (no dependen de `findings`, U12); el visor muestra "bloqueos desconocidos", nunca "sin bloqueos". Si es `tasks` el que no se puede leer, el visor conserva la última etapa con su antigüedad (§7.2).
- **Hallazgos resueltos (B-05):** se aplica la misma regla de decisiones que `status` (`queries.py:96-99`, `tasks.py:62-63`); cada hallazgo lleva `resolved` y los resueltos no marcan tarjetas ni aparecen en la zona global (se omiten por defecto).
- **Fases (B-06):** DSDD no tiene "fase actual": `implement` completa a la vez todas las fases listas (`tasks.py:768-791`, `tasks.py:856-861`). Se emite `phases.ready` (lista) y `phases.current` solo si `ready` tiene exactamente un elemento; si no, `null`.
- **`harness.commit`:** `git rev-parse HEAD` del checkout, y `local_changes`; la versión `0.1.0` sola no identifica el commit.
- **Estados desconocidos** se emiten tal cual; el visor decide la columna "Otros".
- **`blockers[].kind`:** `dependency` solo si el mensaje coincide con la regla de DSDD para una dependencia declarada en `depends_on` (DSDD conoce la regla; el visor no hace coincidencia de texto); `finding` si procede de un hallazgo con ID; si no, `unclassified`. `actor` de `status` no se emite como persona que espera.
- **Hallazgos de fase:** los hallazgos bloqueantes con `phase` (que `status` omite de `blockers[]`, `tasks.py:69`) y los que afectan a tasks integradas o canceladas se emiten en `findings` con acreditación explícita (§6.3).
- **Operaciones:** DSDD las asocia a una task con **su propio analizador de argumentos** (el del CLI) y solo para `plan`, `implement`, `finding` e `integrate` con una terna existente en `tasks`; el resto queda con `task: null`. **No hay `kind: confirmation`** (U14): el registro guarda únicamente `state="blocked"` y el texto del bloqueo (`cli.py:242-266`, `storage.py:142-148`) y la causa estructurada se calcula y se descarta (`deliver.py:1017-1019`) (B-01); el piloto **no la persiste**, de modo que una operación de `deliver` bloqueada se emite como `blocked` genérico con `short` (primera línea del texto del bloqueo, truncada) y `reason` completo. `updated_at` y `age_s` salen del registro (`updated`); **no hay umbral ni marca de obsolescencia** (U16): solo la edad.
- **Borradores (`opening`):** DSDD calcula la clave del estado con su propia lógica (`Product.key`), descarta proposals ya congeladas o entregadas, y emite título y fecha de último cambio, que **es el `mtime` del fichero del borrador** (el registro no guarda `updated`; B-08): se documenta como tal y su límite (copias o restauraciones del estado).
- **Errores estructurados:** `{code, scope, message, retryable, component}` (fronteras y matriz en §5.7); un error de una fuente no hace fallar la instantánea, y un `scope` por unidad sustituye al único `components.plans.ok` del esbozo.

### 5.3 Coherencia ante cambios concurrentes

`status` actual no toma locks y puede coincidir con una mutación. DSDD lee la **rama de integración configurada de cada repo** (`Repo.branch`, no el HEAD del checkout: `workspace.py:19-20,120-121`; `tasks.py:43-55`; `proposals.py:357-365`), de modo que una huella basada en HEAD no vería su avance (C-01). El comando calcula una **huella** con:

- por cada repo del manifiesto, **docs incluido**: nombre y SHA de la **rama de integración configurada**; el HEAD del checkout solo como dato informativo;
- los refs `refs/heads/dsdd/*` y `refs/dsdd/*` de cada repo (un `for-each-ref` por repo);
- los ficheros de estado relevantes: `products.json`, `product-branches.json`, `operations/*.json` y `drafts/<clave>/*.json` (nombre, tamaño y `mtime_ns`).

Al inicio del intento **fija** esos SHA y lee todo contra ellos (no contra refs móviles); al terminar recalcula la huella. Si difiere, repite hasta **N intentos** (por defecto 3), descartando por completo lo leído y la caché del intento anterior. Si sigue inestable, emite la instantánea con `consistency.stable = false` y una advertencia, no un error (la inestabilidad **no implica** parcialidad ni error). **`stable` significa «no se observó cambio entre antes y después», no atomicidad:** no detecta el patrón ABA ni una escritura entre dos lecturas que restaure la huella, y se documenta así; el visor no interpreta `stable=true` como coherencia garantizada. Con N=3 un ciclo inestable puede superar los 10 s: se acepta, se muestra como «ciclo lento» y A17 se mide en condiciones estables (B-12). Coste: del orden de 10–15 llamadas git por intento con tres repos (~0,2 s; la v3 decía 8–10 sin contar las ramas de integración). La barrera determinista que prueba esto está en F3 (§12.6).

### 5.4 Rendimiento (requisitos de diseño)

1. Calcular `findings` **una vez por proposal** (no por task).
2. Deduplicar lecturas de git dentro del intento (el spike halló 250 distintas entre 5.355 en el escenario objetivo).
3. Lectura de blobs y refs por lotes (`for-each-ref`, `cat-file --batch`) cuando el perfil lo justifique; opcionalmente concurrencia de hasta ~8 procesos `git` (en el spike 250 llamadas pasaron de 3,9 s a 0,5 s; seguro porque las lecturas usan `GIT_OPTIONAL_LOCKS=0`).
4. Presupuesto: **mediana y p95 ≤ 5 s** en la mezcla de E19 (2 × 20 con 3–4 en `implementing`) en la máquina del spike; se mide también 2 × 50 y se publica sin exigirlo. Método de medida en A17.
5. Arranque: variable `PYTHONDONTWRITEBYTECODE=1` en el subproceso (el auditor comprobó que `uv run --script` crea `__pycache__` en el checkout del harness).
6. **Invariantes de caché y concurrencia (C-07):** la caché vive solo dentro de un intento y su clave incluye repo, argumentos, entrada y **SHA fijado**; se invalida entera al reintentar. La concurrencia tiene tope (≤ 8) y presupuesto total de tiempo; al agotarse el plazo se **cancelan y recogen los procesos hijos** y se devuelve un error de ciclo reintentable, nunca un JSON truncado. Se publica una sola generación por ciclo, sin solapamientos. `GIT_OPTIONAL_LOCKS=0` (`git.py:16-20`) evita bloqueos de índice pero no convierte varias lecturas en una transacción.

Equivalencia semántica: el comando debe producir, para columnas, bloqueos y sprints, **lo mismo que `status`** en todos los fixtures; un test compara ambos (§11).

### 5.5 Optimización de `status` (condicional, U13)

`status` es la consulta que usan hoy las skills y tarda ~83 s en el fixture del spike. Memoizar `proposals.findings` por proposal dentro de una llamada la bajó en el spike a 7,1–8,1 s (resultado exploratorio; sin margen frente a 10 s, y sin demostrar equivalencia). Criterio acordado:

- **Se hace dentro del trabajo de DSDD si el cambio es acotado y probado**, y mantiene el comportamiento. «Acotado» se concreta así: (a) se limita a evitar recomputaciones dentro de una misma llamada a `queries.status` (p. ej. caché de `findings` por proposal y, si hace falta, de `task_status`), sin cambiar formatos, orden, códigos de salida ni errores; (b) una **prueba de caracterización** compara la salida JSON completa de `status` antes y después en todos los fixtures de §11 (incluidos hallazgos ambiguos y error de hallazgos) y falla ante cualquier diferencia; (c) la suite existente de DSDD sigue pasando (`PYTHONPATH=src python -m unittest discover -s tests -v`); (d) se mide la mejora; (e) cabe en ≈ 1 jornada.
- **Si requiere más** (reordenar llamadas, tocar la semántica de `blockers`, cambiar formatos, o la prueba de caracterización revela diferencias), **se separa**: no entra en el piloto y se registra como mejora independiente fuera de las fases (§12.6, F3b).
- `snapshot` **no depende** de esta optimización y su equivalencia se prueba contra el `status` vigente (original u optimizado).
- Es una modificación de DSDD y se hace en la rama y worktree dedicadas del ciclo (§12.5) y solo si cumple el criterio de «acotado». No se ha tocado nada.

### 5.6 Esquema versionado ejecutable (C-06)

En F1 se fija el esquema como **un único fichero** con ejemplos **válidos, parciales e inválidos**, que DSDD publica y el visor copia con comprobación de sincronía (§12.5); no se duplica la misma validación en tres capas: en tiempo de ejecución el visor aplica solo una comprobación mínima (versión y claves obligatorias) y la validación completa vive en las pruebas. Debe definir: claves obligatorias y opcionales; tipos y `nullable`; unicidad de `key` de task, `id` de operación y hallazgo (los **duplicados se rechazan**); `scope` estable de errores; formato de marcas de tiempo; orden; límites de tamaño; y semántica de salida parcial frente a error global. Política de evolución: `schema.version` entero; añadir campos opcionales no cambia la versión; quitar, renombrar o cambiar un tipo la incrementa; el visor **ignora campos desconocidos** y **rechaza una versión no soportada antes de fusionar**, conservando la vista anterior. La identificación del harness incluye `version`, `commit`, `local_changes` y un `dirty_hash` del contenido versionado modificado (un `commit` limpio y uno sucio con la misma `version` no son lo mismo); las mediciones usan un checkout limpio o registran el `dirty_hash`.

### 5.7 Fronteras de error y unidades de fusión (C-02, C-03)

**Fronteras.** Hoy un fallo puntual rompe todo `status`: el ID ambiguo de `proposals.findings` lanza `Blocked` (`proposals.py:367-371`), un registro de operación ilegible rompe `Store.operations` (`storage.py:151-168`) y `cli.main` lo convierte en error global (`cli.py:319-333`). Por eso reutilizar `status` tal cual no cumple U12: `snapshot` define **fronteras de error explícitas por fuente y alcance**; cada error lleva `code`, `scope`, `message` y `retryable`, y distingue **ausencia válida** (la fuente se leyó y no hay dato) de **lectura fallida** (no se pudo leer). Una excepción de programación no se captura como dato vacío (§5.1).

**Unidades de reemplazo.** El visor sustituye datos por unidades con clave estable: producto, proposal (`proposal`), task (`proposal/id/repo`), plan de una task, operación (`id`), borrador (`ref`), hallazgo (`id`). Cada unidad lleva `status` (`ok`, `error`, `unknown`) y `read_at`. Una unidad `ok` reemplaza a la anterior; una unidad ausente en una lectura **correcta** de su colección se **elimina**; una ausente por **lectura fallida** de su colección se **conserva** con su antigüedad. Solo se conservan datos antiguos del alcance fallido; sus campos derivados se marcan desconocidos. Si la identidad de producto o de proposal no es fiable, se conserva la **vista completa anterior**.

**Matriz fuente → campos derivados → si la fuente falla** (en `queries.py:79-88` la `action` solo se evalúa sin bloqueos):

| Fuente | Campos derivados | Si falla |
|---|---|---|
| Lectura de proposal (`propose.yaml`) | título, `opened`, definición de tasks (`depends_on`, `priority`), sprints declarados | la proposal queda `error`; el visor conserva su última versión con antigüedad |
| Estado de una task (refs de task, rama de integración) | `state`, `commit`, pertenencia a sprint | la task queda `error`; se conserva su última etapa con antigüedad (U12) |
| `findings` | `blockers`, `blockers_incomplete`, `action`, hallazgos globales, acreditación de fase, marcas «hallazgo de fase» | `blockers: null`, `blockers_incomplete: true`, **`action: null`** (precondición no evaluable), `findings: null`; la etapa sigue actualizada (U12) |
| Dependencias | tipo `dependency` de `blockers` | se emiten `unclassified`; nunca se inventa la clasificación |
| `plan.yaml` de una task | `phases`, acreditación de la fase de un hallazgo | `phases: null` solo en esa task; los hallazgos de esa fase pasan a la zona global (sin acreditar); las demás tasks no cambian |
| Estados de todos los miembros de un sprint | `integradas/total`, `ready_to_test`, nota de cancelada | si algún miembro es desconocido: conteos y `ready_to_test` en `null` (desconocido) |
| Registro de operación | `operations[]`, asociación a task, edad | error con `scope: operation/<id>`; las demás operaciones se listan |
| Directorio de borradores | `opening` | `opening: null` y error; el visor muestra aviso con antigüedad, no «ninguna» |
| Contadores del resumen | totales por columna, tasks con aviso | el visor los calcula **solo con valores conocidos** y cuenta aparte las tasks desconocidas |

**Equivalencia con `status`.** No se exige igualdad cuando `status` falla: se exige para la **intersección** definida de resultados válidos, y los casos donde `status` falla se caracterizan por separado (F1-A4, F2-A7).

---

## 6. Reglas de presentación

### 6.1 Columnas, orden y agrupación

Siete columnas fijas: `pending` · `planning`+`draft` · `planned` · `implementing` · `implemented` · `integrated` · `cancelled`; estado desconocido → "Otros" con aviso. Lane por repo y sub-lane por proposal (orden de la instantánea). Todas las tasks activas, integradas y canceladas de proposals no entregadas (DSDD excluye las entregadas). Una tarjeta solo cambia de sitio al cambiar de etapa; **se muestra solo la etapa actual**, sin historial (U6).

### 6.2 Avisos de la tarjeta (separados, breves, sin inventar)

| Marca | Origen | Texto |
|---|---|---|
| **Dependencia** | `blockers[kind=dependency]` | "Espera a T01 (implementada en server)", con estado vivo de la dependencia |
| **Bloqueo registrado** | `blockers[kind=finding]` | ID y resumen corto del hallazgo |
| **Bloqueo sin clasificar** | `blockers[kind=unclassified]` | Texto breve; completo al desplegar |
| **Bloqueos desconocidos** | `blockers_incomplete: true` (falló `findings`) | "Bloqueos desconocidos" (la etapa sigue siendo la actual) |
| **Espera de usuario** | operación asociada con acreditación y `kind: question` | "Pregunta pendiente" + edad |
| **Hallazgo de fase** | §6.3 | ID, resumen corto, fase |

Cada marca lleva `short` (≤ ~140 caracteres, primera línea) y el texto completo al desplegar la tarjeta (U7). `actor` nunca se muestra como quien espera. **No hay marca de "aprobación de integración pendiente"**: DSDD no la registra y no se modifica aún (U4); la `action` recomendada puede mostrarse como texto neutro "siguiente: integrar" sin resaltar (O3).

### 6.3 Hallazgos bloqueantes de fase

Un hallazgo con `phase` y `blocking` se muestra junto a la task **y** la fase cuando está acreditado: el par `(task, repo)` de `affected` existe en `tasks` y el ID de fase existe en el `plan.yaml` legible de esa task (`phase_accredited`). Sin esa acreditación se muestra en una **zona global "Hallazgos"** con su referencia literal, sin asociarlo a la tarjeta. Un hallazgo bloqueante de fase no marca la task como bloqueada (así lo hace DSDD, `tasks.py:69`); se presenta como "hallazgo de fase", distinto del bloqueo de la task.

### 6.4 Operaciones y esperas

Zona general "Requiere atención" con las operaciones no completadas, con su tipo (`question` pregunta pendiente, `role` rol pendiente — no necesariamente el usuario —, `blocked`, `interrupted`, `running`), **edad** y motivo breve. Una operación de `deliver` bloqueada aparece como `blocked` genérico con el motivo breve; no se distingue aquí la confirmación de entrega (U14). Una operación asociada con acreditación aparece también en su tarjeta, sin desaparecer de la zona general. **Se muestra la edad de cada espera u operación (tiempo desde su última actualización) sin ningún umbral ni clasificación de obsoletas por tiempo** (U16): no se atenúan, agrupan ni ocultan por antigüedad. La edad se presenta como dato, no como interpretación: una operación `running` antigua no prueba que el proceso siga vivo ni que haya muerto.

### 6.5 Proposals en apertura

Zona sobre el tablero con `opening` (título, fecha de último cambio). Si el componente `drafts` falla, la zona se sustituye por un aviso con su antigüedad (no por "ninguna"). Un borrador abandonado se ve con su edad.

### 6.6 Sprints

Etiqueta del sprint en la tarjeta; resumen por proposal con `integradas/total` y "listo para probar"; el grupo implícito se rotula "Sprint único (implícito)"; un sprint puede incluir varios repos. **Regla de DSDD:** una task cancelada no cuenta como integrada, así que el sprint no queda listo para probar mientras la contenga; el resumen lo explica en una línea ("1 cancelada: DSDD no la cuenta como integrada"). Sin resultados de pruebas de deliver.

### 6.7 Fases

"n/m fases" desde `plan.yaml`. Se muestran las fases listas (`ready`); la «fase actual» solo si hay exactamente una, con `state == implementing` y plan legible (DSDD no define fase actual, B-06). La lectura del plan se decide por `state`, no por `commit == null` (`planning` tiene commit sin `plan.yaml`; `cancelled` tiene commit nulo).

### 6.8 Etapa frente a actividad real, y agentes

La **etapa** es el estado de la task (columna). La **actividad real** es lo que DSDD registra de operaciones asociadas (en curso, bloqueada, pregunta, rol); no se muestra "inactiva" ni "sin actividad", porque la ausencia de operación no prueba que nadie trabaje. **Agentes:** investigación acotada (S7): `orca agent list` expone por agente solo tipo, estado (`working`/`done`), `workspace`, `worktreeId`, título y último mensaje; no expone directorio de trabajo ni task, y las worktrees de task de DSDD viven en el estado, no como workspaces de Orca. **Conclusión provisional: no hay asociación agente↔task fiable; queda fuera del piloto.** Una cifra por workspace ("N agentes trabajando") es posible solo dentro de Orca y no atribuible a tasks; se decide en O4. S7 profundiza como máximo una jornada (qué exponen las sesiones de Claude y OpenCode) y no bloquea nada.

### 6.9 Reinicios

Sin explicación (U6): una task que retrocede por una revisión de proposal se ve en su etapa actual. Se documenta como limitación (§14), no como defecto.

---

## 7. Visor

### 7.1 Ciclo y refresco

Un ciclo: ejecutar `snapshot`, validar `schema`, fusionar, publicar. Intervalo por defecto 10 s, configurable (`--interval`, variable, fichero de usuario). **Nunca dos ciclos a la vez.** El siguiente ciclo empieza `interval` después del inicio del anterior; si uno dura más, el siguiente empieza al terminar y se muestra "ciclo lento (N s)". Tiempo máximo por ciclo = máx(3 × intervalo, 30 s). Reintentos: los errores transitorios (proceso agotado por tiempo, instantánea inestable, error de git puntual) se reintentan cada ciclo; los permanentes y estables (manifiesto inválido, versión de esquema no soportada, producto no identificable) se muestran con su informe, con **backoff** (ciclos cada vez más espaciados hasta 60 s) y un **«Actualizar ahora»** que es una petición `GET` al servicio local que solo adelanta el siguiente ciclo (efecto interno del visor; no escribe en el producto ni inicia un ciclo si hay uno en curso). El ciclo de 10 s del requisito U2 incluye arranque del proceso, `snapshot`, normalización y publicación; el spike exploratorio midió 3,9 s para la parte de git del fixture sintético con las optimizaciones; la medición de aceptación está en §3.4.

### 7.2 Lecturas parciales y vista anterior

El visor conserva **por componente** su último estado válido con `read_at`:

- Instantánea completa: se reemplaza todo.
- Instantánea con componentes fallidos: se actualizan los correctos; de los fallidos se **mantiene la última información con su antigüedad** ("hace 4 min") y el error visible.
- **Falla `findings`** (U12): la etapa (`tasks`) se actualiza y los bloqueos se marcan como **desconocidos**; no se conservan bloqueos viejos como si fueran vigentes.
- **Falla `tasks`** (no se puede leer la etapa): se **preserva la última etapa válida con su antigüedad**, marcada desactualizada.
- `consistency.stable = false`: se muestra pero marcada como "posiblemente inconsistente".
- **Alcance no identificado** (producto no detectable, esquema ilegible, `product`/`proposals` fallidos o error global): se conserva **la vista anterior completa**, marcada desactualizada, con el informe del error.
- Estado en la barra: hora de la última lectura **completa** correcta, su edad en vivo, indicador de actualización en curso, `ok`/`parcial`/`fallido`, avisos con detalle.

### 7.3 Errores y arranque

Antes de identificar el producto el visor imprime un informe y termina con código distinto de cero; después, nunca termina y reintenta. El informe es Markdown copiable, también visible en la página: qué se intentó (cwd, `--root`, variables, ruta del harness), candidatos encontrados con motivo de descarte, comando exacto, código de salida, `stdout`/`stderr` truncados indicando el recorte, versiones (visor, harness con commit, Python, `uv`), causas probables y siguiente paso, y aviso de solo lectura. Para localizar el harness: `--dsdd`, `DSDD_ROOT`, o resolución de la skill instalada en el producto (por verificar, S4). Varios productos candidatos o ninguno → error explicativo que lista candidatos (búsqueda de `product.yaml` en el cwd y un nivel por debajo, solo para el diagnóstico) e indica `--root`.

### 7.4 Configuración

Flags y variables: `--root`, `--dsdd`, `--state-dir`, `--interval`, `--port`, `DSDD_STATE_DIR`. **No hay opción de host: el servicio escucha solo en loopback** (C-04). Fichero opcional de usuario `~/.config/dsdd-visual/config.toml` para intervalo, puerto y rutas. **Las columnas son fijas en el piloto (siete, §6.1): no hay sobrescritura** (C-09; el acuerdo era columnas fijas). El visor nunca escribe en repos del producto ni en el estado de DSDD.

---

## 8. Interfaz web

Decisión del usuario: web local, accesible en el navegador integrado de Orca o en cualquier otro. HTML+CSS+JS sin build y sin dependencias de frontend; servidor con la biblioteca estándar. Objetivo: panel de Orca al 50 % o más de la pantalla; desplazamiento con trackpad en ambos ejes; adaptación al ancho.

- Tablero con columnas fijas de ancho mínimo (~150–170 px), cabecera de columnas y etiqueta de lane `sticky`; desplazamiento horizontal y vertical nativo; vista compacta por debajo de ~700 px.
- Barra de estado fija (última lectura completa, edad, actualizando, estado, avisos).
- Zonas plegables encima del tablero: proposals en apertura, requiere atención, hallazgos globales.
- Resumen global de totales por columna, tasks con aviso, operaciones por tipo, sprints listos.
- Seguridad de salida: todo el texto (títulos, motivos, hallazgos, preguntas) se renderiza con `textContent`, nunca `innerHTML`; CSP `default-src 'self'`; `X-Content-Type-Options: nosniff`; la instantánea se sirve por `fetch`, no embebida en HTML.
- Validación en el navegador de Orca: spike S1 (¿se abre la pestaña con un comando y funciona a ≥ 50 %?). La persistencia entre reinicios es deseable, no requisito.

---

## 9. Instalación

Nativa, sin Docker en el piloto (U3). Requisitos: Python ≥ 3.11, `uv`, `git`, el checkout de DSDD. El comando se lanza **manualmente desde la carpeta del producto**: `dsdd-visual` (instalado con `uv tool install --editable <ruta>`) o `uv run --project <ruta> dsdd-visual`. Dependencias del visor: biblioteca estándar; PyYAML ya no es necesario en el visor porque DSDD interpreta sus formatos. Red: solo permitida en la instalación o warm-up (`uv` resuelve `PyYAML==6.0.3` del harness); en régimen normal se usa `uv run --offline` tras el warm-up, documentado y probado desde caché limpia (el auditor señaló que en frío puede necesitar red). Ni el visor ni `snapshot` usan IA ni red en funcionamiento normal. Al crear el repo: `CLAUDE.md`/`AGENTS.md` propios y, previa confirmación del usuario, actualizar `~/Documents/CLAUDE.md` §6; este plan no toca esos ficheros.

---

## 10. Seguridad y privacidad

El visor expone en HTTP local datos sensibles (rutas, comandos, `stdout`/`stderr`, títulos, motivos, preguntas) aunque no escriba: `GET` también puede divulgar (C-04). Medidas del piloto:

- **Solo loopback:** escucha en `127.0.0.1`; no existe opción para otra dirección, y un intento de configurarla se rechaza.
- **Solicitudes:** solo `GET`; el resto → 405. Se valida `Host` **con puerto**; si hay `Origin`, debe ser el propio; el `Origin` ausente se acepta solo en peticiones de navegación del mismo origen o de herramientas locales según la política documentada en F4. La ausencia de CORS **no** se toma como protección: las lecturas entre orígenes se bloquean por validación de `Host`/`Origin` y por no devolver cabeceras permisivas.
- **Recursos:** solo las rutas previstas (`/`, estáticos, `/api/snapshot`, refresco), sin listado de directorios ni redirecciones a rutas no previstas.
- **Límites:** tiempo y tamaño del subproceso y de la respuesta; informes escapados y truncados con indicación del recorte.
- **Salida:** `textContent`, CSP `default-src 'self'`, `nosniff` (§8).
- **Límite asumido:** cualquier proceso local del **mismo usuario** puede leer el servicio y los informes pueden contener secretos; no hay autenticación porque no hay acciones, y se documenta.
- No se escribe en repos, estado ni (salvo `PYTHONDONTWRITEBYTECODE`) en el checkout del harness.

---

## 11. Pruebas con fixtures aislados

Todo fixture se construye con el harness real (`build_fixture.py` es el punto de partida; el generador reproducible se entrega en F0), en directorios temporales con `--root` y `--state-dir` explícitos; nunca se toca `~/.local/state/dsdd` ni un producto real. Se anota el commit del harness y su `dirty_hash`.

**Escenarios**

| ID | Escenario |
|---|---|
| E0 | Producto vacío |
| E1 | Solo borrador (apertura) |
| E1b | Borrador ya congelado: no aparece como apertura |
| E2 | Todo `pending` |
| E3 | Mezcla: `planning`, `planned`, `implementing`, `implemented`, `integrated`, `cancelled` |
| E4 | Misma ID en dos repos y dos proposals |
| E5 | Dependencia no cumplida |
| E6 | Hallazgo bloqueante de task |
| E6b | Hallazgo bloqueante con `phase`: acreditado (junto a task y fase) y no acreditado (zona global); hallazgo sobre task integrada/cancelada; hallazgo cerrado por decisión (no aparece) |
| E7 | Bloqueo sin clasificar |
| E8 | Sprints explícitos entre repos, implícito, y con task cancelada (explicación) |
| E9 | Pregunta pendiente asociada |
| E10 | `waiting-role`, `interrupted`, `blocked`; sin asociación |
| E11 | Operación no asociable |
| E12 | Proposal entregada (registro mínimo sintético): desaparece |
| E13 | Dos productos candidatos |
| E14 | Sin producto |
| E15 | Manifiesto inválido (exit 2) / error de contrato: permanente → backoff; error transitorio → reintento |
| E16 | `plan.yaml` ilegible: instantánea parcial, componente `plans` en error |
| E17 | Hallazgos ambiguos: `findings` falla → `blockers: null`, la etapa sigue actualizada, el visor muestra "bloqueos desconocidos" y nunca "sin bloqueos"; y, si además `tasks` falla, conserva la última etapa con su antigüedad |
| E18 | Estado desconocido |
| E19 | Escala y **medición de aceptación (§3.4)**. **Mezcla objetivo fijada:** 2 proposals × 20 tasks, 3–4 en `implementing` (más 1 integrada, 1 implementada, 1 planificada, 1 con hallazgo bloqueante de fase, 1 cancelada); además 2×50 y un caso con muchos refs de hallazgos; IDs T00–T99 y varias proposals |
| E20 | Fases: `implementing` parcial; plan con dos fases listas (`current` nulo); `planning` sin plan; `draft` |
| E21 | `deliver` bloqueado por confirmación: se muestra como `blocked` genérico con motivo breve y edad (sin rótulo de confirmación) |
| E22 | Task que retrocede por revisión: se muestra solo la etapa actual |
| E23 | Operación antigua (horas): se muestra con su edad, sin atenuarla, agruparla ni marcarla como obsoleta |
| E24 | Mutación concurrente durante la lectura, tres casos **separados**: (a) cambio detectado → reintento; (b) reintentos agotados → `stable=false` (éxito, no necesariamente parcial); (c) error de lectura → parcial. Incluye avance de una rama de integración distinta de HEAD |
| E25 | Componente inaccesible durante varios ciclos: el visor mantiene su última información con antigüedad |
| E26 | Alcance no identificado tras un ciclo bueno: se conserva la vista anterior |
| E27 | Título con `<script>` y marcado en motivos |

**Grupos de pruebas (cada uno con su comando y su resultado, siempre por separado):**

| Grupo | Repo | Qué es | Comando / herramienta | Cuándo |
|---|---|---|---|---|
| **G1** | DSDD | **Suite existente completa** del harness (`unittest`, 25 ficheros `test_*.py` en `tests/`) con fixtures aislados | `PYTHONPATH=src python -m unittest discover -s tests -v` con el intérprete del `.venv` de DSDD, en la worktree de trabajo | **En toda fase que cambie DSDD** (F1–F3) y en F6; la línea base con fallos preexistentes por ID se fija en F0; no se admiten fallos nuevos ni pruebas saltadas |
| **G2** | DSDD | Pruebas **nuevas** de `snapshot` (esquema válido/parcial/inválido; no escritura; equivalencia con `status` en la intersección; inyección de fallos de Git, YAML/JSON, permisos, lectura interrumpida y ID ambiguo; barreras deterministas de concurrencia; orden; códigos de salida) y, solo si F3b, **caracterización de `status`** antes/después con errores incluidos | mismo runner `unittest`, ficheros nuevos `tests/test_snapshot_*.py`; herramienta de medición **fuera** de la suite por defecto | F1–F3 |
| **G3** | DSDD-Visual | **Suite propia del visor**: validación, fusión por unidad, ciclo, servicio y seguridad, informe de error; **G3-navegador**: DOM y accesibilidad básica, texto hostil, estados parciales, actualización viva, desplazamiento en ambos ejes, cabeceras `sticky`, viewports 600/900/1400, comprobaciones geométricas (capturas solo como evidencia de regresión) | `unittest` del visor; navegador: **CLI de navegador de Orca** (`tab create`, `viewport`, `scroll`, `snapshot`, `eval`, `screenshot`, `console`) y/o Playwright como dependencia de desarrollo (se decide en el detalle de F5) | F4–F6 |
| **Orca** | DSDD-Visual | Apertura y comprobación en la pestaña de navegador de Orca, automatizada hasta donde la CLI llega (§12.8 lo que no) | CLI de Orca | F0 (S1), F5, F6 |
| **E2E** | ambos | **Una** prueba extremo a extremo con un fixture real y el `snapshot` real de DSDD; los casos combinatorios se prueban en su capa y no se repiten en el navegador | `unittest` del visor | F4, F5, F6 |

**Propiedad de los escenarios.** DSDD (G2): E0–E12, E15 (manifiesto inválido), E16–E18, E20–E24, esquema y no escritura. Visor (G3): E13/E14 (informe de error), E15 (backoff), E17 (fusión «bloqueos desconocidos»), E19 (medición de aceptación), E25–E27 y la vista. Las auditorías no sustituyen a ninguno de estos grupos.

**Matriz de trazabilidad (requisito → fuente → prueba → criterio)**

| Requisito | Fuente en `snapshot` | Escenarios | Criterios |
|---|---|---|---|
| Etapas, identidad, orden | `tasks` | E2–E4, E18 | A6–A9 |
| Bloqueo/dependencia/espera por separado | `blockers`, `operations` | E5–E7, E9 | A10 |
| Hallazgos de fase | `findings`, `phases` | E6b | A11 |
| Apertura | `opening` | E1, E1b | A12 |
| Esperas y edad | `operations` | E9–E11, E21, E23 | A13, A14 |
| Sprints | `proposals[].sprints` | E8 | A15 |
| Fases | `tasks[].phases` | E20 | A16 |
| Parcialidad y vista anterior | `components`, `consistency` | E16, E24–E26 | A18–A20 |
| Rendimiento | todo | E19 | A17 |
| Seguridad de salida, solo lectura | — | E27, no-escritura | A5, A23 |

---

## 12. Fases ejecutables y ciclo de ejecución

El trabajo se organiza en **fases secuenciales**. Cada fase se ejecuta con un **bucle**: Claude detalla el plan de la fase, Codex la implementa, OpenCode la valida; **solo tras un OK de validación con evidencia se inicia la siguiente**. Esto no es un calendario: es el procedimiento que el coordinador ejecutará después. **Ninguna fase está iniciada ni aprobada** (estado en §12.7).

### 12.1 Roles y artefactos

| Rol | Agente | Hace | No hace |
|---|---|---|---|
| **Planificador** | Claude | Detalla la fase en `docs/fases/Fn/plan.md`: pasos, ficheros, pruebas con comandos exactos, criterios de aceptación objetivos, riesgos; lo contrasta con el código (citas `fichero:línea`). Resuelve las preguntas que Codex devuelva. | Implementar. Aprobar. |
| **Implementador** | Codex | Implementa **solo** lo que dice el plan en el repo y la rama indicados; ejecuta todas las verificaciones; escribe `informe-implementacion.md` (cambios, comandos con salida, desviaciones, huecos conocidos). Si el plan es ambiguo o contradictorio devuelve `bloqueado` con preguntas en lugar de decidir. | Validar su propio trabajo. Debilitar o borrar pruebas para que pasen. Ampliar alcance sin declararlo. |
| **Validador** | OpenCode (sesión nueva, sin el razonamiento del implementador) | Comprueba el plan (¿criterios verificables?), reejecuta por su cuenta las verificaciones sobre el SHA indicado, contrasta cada criterio con evidencia y escribe `informe-validacion.md` con veredicto **OK** o **KO**, y hallazgos con severidad y evidencia. | Modificar código o plan. Dar OK sin reejecutar. |
| **Coordinador** | Sesión de Orca del usuario | Lanza cada paso, aplica la puerta de OK (§12.3), actualiza `docs/fases/estado.md` **solo** a partir de evidencia, enruta la retroalimentación y escala al usuario. | Aprobar sin informe de validación. |

Artefactos por fase, en `DSDD-Visual/docs/fases/Fn/`: `plan.md` (versión numerada), `informe-implementacion.md` (uno por iteración), `informe-validacion.md` (uno por iteración), `evidencia/` (salidas completas de comandos, resultados crudos de mediciones, capturas) y `cierre.md` (escrito por el coordinador al emitir OK).

### 12.2 Pasos del bucle de una fase

| # | Paso | Entrada | Salida | Condición para pasar |
|---|---|---|---|---|
| 0 | **Admisión** (coordinador) | Fase anterior con `cierre.md` OK y SHAs; repos en el SHA indicado; autorización del usuario vigente | Fase marcada «En detalle» | Todas las entradas existen; si falta una, no se inicia |
| 1 | **Detalle** (Claude) | Este plan, `cierre.md` anterior, código a los SHAs | `plan.md` v1 | Cada criterio del plan tiene comando o procedimiento y resultado esperado; sin «revisar», «asegurar» ni equivalentes sin criterio |
| 2 | **Precomprobación** (Codex, solo lectura) | `plan.md` | «sin objeciones» o lista de preguntas | Máx. 2 rondas con Claude; si siguen preguntas, se escala al usuario |
| 3 | **Implementación** (Codex) | `plan.md`, rama de trabajo | commits en la rama, `informe-implementacion.md` | Informa SHA final y resultado de cada verificación propia |
| 4 | **Validación** (OpenCode) | `plan.md`, SHA final, instrucciones de §12.4 | `informe-validacion.md` | Veredicto con la tabla criterio→evidencia completa |
| 5 | **Puerta** (coordinador) | Informe de validación | OK → `cierre.md`; KO → paso 6 | Criterios de §12.3 |
| 6 | **Corrección** (Codex) | Hallazgos del validador | Nuevos commits, `informe-implementacion.md` iteración n+1; vuelve al paso 4 | Responde a cada hallazgo: corregido (SHA) o discutido (evidencia) |

Orden de lectura del validador: primero **plan y código**, y solo después el informe del implementador, para no anclarse en sus conclusiones.

### 12.3 Puerta de OK (condiciones objetivas)

El coordinador solo emite OK si **todas** se cumplen, y las comprueba en los ficheros, no en mensajes:

1. `informe-validacion.md` del **último** SHA, con veredicto **OK** emitido por un agente distinto del implementador.
2. Tabla de criterios de aceptación de la fase completa, con **evidencia enlazada** (salida de comando o fichero en `evidencia/`) para cada criterio y resultado «cumple».
3. El SHA validado es el **HEAD actual** de la rama (ningún commit posterior a la validación) y el árbol de trabajo está limpio.
4. Las verificaciones declaradas (grupos G1–G3 de §11 que apliquen) reejecutadas **por el validador** con comandos y códigos de salida registrados; ninguna prueba omitida, saltada sin motivo ni debilitada respecto al plan.
5. Sin hallazgos **críticos o altos** abiertos; los medios o bajos pasan al plan de la fase siguiente con ID, o se corrigen.
6. Los criterios marcados «**entorno del usuario**» están **fuera del OK técnico**: constan como `PENDIENTE-USUARIO` y solo bloquean la fase que el plan indique. No se declaran cumplidos sin evidencia aportada por el usuario.

El estado en `docs/fases/estado.md` puede ser **OK técnico (SHA, fecha, informe)** o **OK completo** si además se aportó la evidencia del usuario.

### 12.4 Fallos, retroalimentación y escalado

| Situación | Tratamiento |
|---|---|
| Validación **KO** | Hallazgos con ID `Fn-Vk-nn` (fase, iteración, número), severidad y evidencia → Codex (paso 6). El validador solo reverifica los criterios fallidos **más la regresión completa** (G1 completo siempre). |
| **KO repetido** o hallazgo de diseño | **Sin tope fijo de iteraciones** (decisión del usuario): se itera mientras cada KO aporte información nueva. Si el mismo hallazgo reaparece sin progreso, o el fallo es de diseño, vuelve a Claude para revisar el plan (`plan.md` v+1) o, si hace falta una decisión que no es técnica, se escala al usuario con los informes. |
| **Desacuerdo** Codex–OpenCode | Claude arbitra **solo** según los criterios del plan; si el plan no lo decide, decide el usuario. Nunca se resuelve relajando un criterio. |
| Plan **defectuoso** (criterio no verificable o contradictorio) | El validador emite KO «plan defectuoso»; vuelve a Claude (paso 1), no a Codex. |
| Prueba **intermitente** | Se ejecuta ≥ 3 veces; una prueba que alterna resultado no puede pasar silenciosamente: es hallazgo alto hasta estabilizarla o aislarla con justificación aceptada por el plan. |
| **Entorno** impide validar (permiso, red, Orca) | Se registra como bloqueo de entorno con el motivo; el criterio queda `NO VERIFICADO` (no «cumple») y se escala al usuario. |
| Agente **cae o agota tiempo** | Se relanza el paso con las mismas entradas y se conserva el trabajo en la rama; no se reutiliza una validación de un SHA anterior. |
| **Desviación** de alcance de Codex | Debe figurar en su informe; el validador la juzga: toda desviación no declarada es hallazgo alto. |
| Cambio de contrato tras cerrar una fase de DSDD | Fase **enmienda** `Fn.a` (§12.5) y revalidación de ambos repos. |

### 12.5 Repos, orden y coordinación

| Repo | Ruta | Estado actual | Uso |
|---|---|---|---|
| **DSDD** | `/Users/igoribanez/Documents/Personal/DSDD` | `main` en `8b2a58b` con cambios ajenos sin commitear; existe otra worktree (`~/orca/workspaces/DSDD/DSDD-2`, rama `simplify-audit`) | **No se trabaja en su árbol.** Se crea una worktree nueva desde `8b2a58b` en una rama dedicada (p. ej. `visual-snapshot`). Las ramas y worktrees ajenas no se tocan. |
| **DSDD-Visual** | `/Users/igoribanez/Documents/Personal/DSDD-Visual` | Repo Git sin commits, solo `docs/` | Rama `main` del propio repo; contenido de producto desde F0 (fixtures) y F4. |

- **Orden:** DSDD primero (F1–F3, el productor del contrato) y visor después (F4–F5), con F0 previa y F6 al final. **La secuencia estricta (una fase tras otra) es decisión del usuario**: no se paraleliza el visor con DSDD aunque el esquema esté estable.
- **Acoplamiento controlado:** el visor fija en `compat/dsdd.json` el commit de DSDD y la versión de esquema con los que se validó; el visor **no** se valida contra un commit de DSDD sin `cierre.md` OK. Los ejemplos válidos, parciales e inválidos del esquema se **generan en DSDD** (F1/F2) y se copian al visor con una comprobación de sincronía (hash) para evitar dos definiciones.
- **Enmienda:** si una fase posterior descubre un defecto de contrato en DSDD, no se parchea ad hoc: se abre una fase `Fn.a` (alcance mínimo) en DSDD con su propio bucle y, al cerrarla, se **revalidan** las pruebas de contrato del visor y se actualiza `compat/dsdd.json`.
- **Commits y ramas:** son parte de la ejecución cuando son necesarios; **el usuario ya autorizó ramas, worktrees y trabajo reversible sin nueva aprobación** (los commits solo si hacen falta, p. ej. para anclar un SHA validado; la regla del usuario prohíbe atribución a IA en commits y documentos y los mensajes se redactan con su autoría). Integrar la rama de DSDD en su `main` **no** forma parte del ciclo: lo decide el usuario al final de F3 o de F6.
- **Reglas del repo DSDD** (`AGENTS.md`): fixtures aislados, preservar cambios sin commitear, documentar el contrato (`docs/workflow.md`, modelo) en el mismo cambio.

### 12.6 Fases

Todas las fases son secuenciales (F0 → F1 → … → F6). Las estimaciones son jornadas de trabajo asistido que **incluyen** detalle, implementación, validación y una ronda de correcciones; rangos amplios y **confianza baja**.

#### F0 · Línea base, fixtures y spikes — *repos: DSDD-Visual (fixtures, docs); DSDD (solo lectura, worktree limpia)*

**Dependencias:** autorización del usuario para ejecutar los ciclos (concedida). Ninguna fase previa.
**Alcance:**
1. **Línea base de la suite completa de DSDD (G1)** en una worktree limpia a `8b2a58b`: comando, versión de Python y PyYAML, nº de tests, fallos o errores preexistentes (por ID), duración; dos ejecuciones para detectar intermitencias.
2. **Generador de fixtures reproducible** (parte de `evidence/perf-spike/build_fixture.py`) parametrizable: proposals, tasks por proposal, tasks en cada estado, hallazgos (de task, de fase, cerrados, ambiguos), canceladas, sprints explícitos e implícitos, operaciones (pregunta, rol, bloqueada, interrumpida), borradores, refs. Debe lograr la **mezcla de E19** con **3–4 tasks en `implementing`**; descubrir cómo alcanzar `implementing` de forma determinista (`tasks.py:768-861`), y cómo generar canceladas y hallazgos de fase; si algo no se puede con el harness real, se documenta y se propone alternativa.
3. **S4:** regla de detección de producto y de localización del harness (cwd, un nivel, registro, enlace de skill) con evidencia en fixtures; el caso de un producto real queda marcado para el entorno del usuario.
4. **S5:** qué registra `deliver` bloqueado (estado, texto, edad) con fixture; solo describir.
5. **S6:** arnés determinista de lectura concurrente con mutación (barrera) para medir qué fallos e inconsistencias produce hoy `status`; define los casos de F3.
6. **S7 (≤ 1 jornada):** qué exponen Orca y las sesiones de agente para asociar agente↔task; veredicto fiable/no fiable.
7. **Arranque en frío** de `uv run --script` con caché aislada (`UV_CACHE_DIR` temporal) y `--offline` tras el calentamiento.
8. **S1 automatizado:** con la CLI de Orca abrir una pestaña de navegador en una página local de prueba, fijar viewport a 600/900/1400, desplazar y verificar geometría y cabeceras `sticky` por `eval`/captura. Redactar el **protocolo manual** (§12.8) para lo que no se automatiza.
**Fuera de alcance:** código del producto; cambios en DSDD.
**Entregables:** `docs/fases/F0/*` con resultados y evidencia cruda; `fixtures/` del generador en DSDD-Visual; plan de la F1 afinado con los hallazgos.
**Verificaciones:** el generador se ejecuta dos veces y los `status` normalizados coinciden; G1 completo en la línea base; resultados de cada spike con comandos.
**Criterios de aceptación:**
- F0-A1. Existe el registro de la línea base de G1: comando exacto, código de salida, tests ejecutados/fallidos/con error/saltados, duración y entorno, en dos ejecuciones; los fallos preexistentes figuran por ID. El `git status` del árbol original de DSDD es idéntico antes y después.
- F0-A2. El generador produce con los mismos parámetros dos fixtures con `status` normalizado idéntico (SHAs y marcas de tiempo normalizados).
- F0-A3. Un fixture generado con los parámetros de E19 muestra, en el JSON de `status`: 2 proposals, 40 tasks, ≥ 3 y ≤ 4 en `implementing`, ≥ 1 integrada, ≥ 1 implementada, ≥ 1 cancelada y ≥ 1 hallazgo bloqueante con `phase`; o se documenta con evidencia qué parte no se puede generar y la alternativa aceptada.
- F0-A4. S4, S5, S6 y S7 tienen un informe con comandos, salidas, conclusión e implicaciones para F1–F5; S6 incluye la tasa observada de lecturas inconsistentes o fallidas en N ≥ 50 intentos por caso.
- F0-A5. Se registran tiempos de arranque en frío (caché vacía) y en caliente, con y sin `--offline`, de `uv run --script workflow.py --help`.
- F0-A6. S1 automatizado: pestaña creada y navegada con la CLI de Orca, viewport a los tres anchos, desplazamiento vertical y horizontal con cambio de `scrollLeft`/`scrollTop` comprobado y cabeceras `sticky` comprobadas; evidencia en `evidencia/`; o constancia de qué comando no existe o falla.
- F0-A7. Ningún fichero de DSDD (árbol original) ni de productos reales modificado; el repo del visor contiene solo `docs/` y `fixtures/` (y, si hace falta, `tools/`).
- F0-A8. El estado real (`~/.local/state/dsdd`) y la caché real de hooks no cambian durante F0 (huella antes/después), y los efectos inevitables fuera de los repos (`/tmp/dsdd-suite-resources-<uid>`, worktree nueva) quedan registrados.
- F0-A9. Se entrega un manifiesto con el hash de cada entregable y `docs/fases/F0/hallazgos-para-F1.md`. *(A8 y A9 se añadieron al detallar F0, ver `fases/F0/plan.md`.)*
**Entorno del usuario:** protocolo manual de S1 (panel de Orca ≥ 50 %, trackpad): `PENDIENTE-USUARIO`, **necesario antes de iniciar F5**.
**Estimación:** 1,5–3 jornadas.

#### F1 · DSDD: contrato y núcleo de `snapshot` — *repo: DSDD (worktree y rama dedicadas)*

**Dependencias:** F0 con OK técnico; línea base G1; generador de fixtures.
**Alcance:** subcomando `snapshot` de solo lectura registrado en `_read_only` y `_dispatch`; reutiliza `workspace.discover`; **esquema versionado ejecutable** (§5.6) con ejemplos válidos, parciales e inválidos; **marco de fronteras de error** por fuente y alcance (§5.7); identificación del harness (`version`, `commit`, `local_changes`, `dirty_hash`); fuentes: producto/manifiesto, proposals (título, `opened`, orden explícito), tasks (etapa, commit, prioridad, `depends_on`, pertenencia a sprint, orden), sprints (conteos, `ready_to_test`, nota de cancelada). Las fuentes de F2 se emiten como `not-implemented` en `components` (la salida de F1 es un contrato parcial, no la final).
**Fuera de alcance:** hallazgos, bloqueos, acciones, fases, operaciones, borradores (F2); coherencia y rendimiento (F3).
**Entregables:** `src/dsdd/snapshot*.py`, subparser, documentación del contrato en `docs/workflow.md`, esquema y ejemplos, tests nuevos.
**Verificaciones:** G1 completo (sin regresiones frente a la línea base de F0); G2: pruebas de esquema (válido, parcial, inválido), no escritura, equivalencia con `status` en la intersección de resultados válidos, inyección de fallos de las fuentes de F1, orden con `opened` invertido, códigos de salida.
**Criterios de aceptación:**
- F1-A1. G1 completo: mismos resultados que la línea base (0 fallos nuevos) y las pruebas nuevas pasan; comandos y salidas en `evidencia/`.
- F1-A2. Ejecutar `snapshot` N ≥ 20 veces no cambia ningún fichero de docs, repos, estado (incluido el **número de ficheros de `operations/`**) ni del checkout de DSDD salvo artefactos ignorados documentados.
- F1-A3. La salida de F1 valida contra el esquema; los ejemplos inválidos son rechazados por el validador del esquema con el motivo esperado (claves obligatorias, tipos, duplicados, versión no soportada).
- F1-A4. En todos los fixtures de F0, para tasks y sprints, `snapshot` y `status` coinciden en `state`, `commit` y `ready_to_test` (comparación automatizada); donde `status` falla, la prueba verifica que `snapshot` emite error de alcance y no datos vacíos.
- F1-A5. Con una proposal cuyo `propose.yaml` es ilegible, `snapshot` devuelve éxito parcial con error de alcance de esa proposal y los demás datos; un manifiesto inválido o varios productos devuelve error global con código 2/3 y JSON `{error, exit_code}`; un error de programación (excepción inesperada) devuelve código 4, no una instantánea vacía.
- F1-A6. Las proposals salen ordenadas por `opened` y luego ID, comprobado con fechas invertidas respecto al orden alfabético.
- F1-A7. `harness.commit` coincide con `git rev-parse HEAD` del checkout y `dirty_hash` cambia al modificar un fichero versionado.
**Entorno del usuario:** ninguno.
**Estimación:** 2–4 jornadas.

#### F2 · DSDD: fuentes derivadas — *repo: DSDD*

**Dependencias:** F1 OK técnico.
**Alcance:** hallazgos (acreditación de fase, `resolved`, hallazgos de tasks integradas o canceladas), bloqueos tipados (`dependency`/`finding`/`unclassified`), acciones con regla de invalidación (`action: null` cuando los bloqueos o la etapa son desconocidos), fases (`total`, `completed`, `ready`; lectura del plan por `state`), operaciones (asociación con el analizador del CLI, edad, `blocked` genérico para `deliver`, aislamiento por registro), proposals en apertura (`drafts`, `mtime`, descarte de congeladas y entregadas), y la **matriz de invalidación** completa de §5.7 con unidades de reemplazo por clave.
**Fuera de alcance:** coherencia y rendimiento (F3); presentación.
**Entregables:** módulos de fuentes, tests E5–E11, E17, E20–E23, ejemplos parciales ampliados, documentación del contrato completa.
**Verificaciones:** G1 completo; G2 con inyección de fallos por fuente (Git, YAML/JSON malformado, permisos, lectura interrumpida, ID de hallazgo ambiguo), equivalencia con `status` en `blockers` y `action` donde `status` es válido, no escritura.
**Criterios de aceptación:**
- F2-A1. G1 completo sin regresiones frente a la línea base; las pruebas nuevas pasan.
- F2-A2. Para cada fila de la matriz de §5.7 existe al menos una prueba que provoca el fallo de la fuente y verifica **todos** los campos derivados: valor `null`/desconocido, error con `scope`, y que los datos de otras unidades no cambian.
- F2-A3. Con `findings` fallando (ID ambiguo), `state` y `commit` de todas las tasks salen actualizados, `blockers` es `null`, `blockers_incomplete` es `true`, `action` es `null` y la salida es éxito parcial; nunca `blockers: []`.
- F2-A4. Un registro de operación corrupto produce un error con `scope: operation/<id>` y las demás operaciones se listan.
- F2-A5. La asociación operación→task solo ocurre para `plan`, `implement`, `finding` e `integrate` con terna existente; una operación de `deliver` bloqueada sale como `blocked` genérico con `short` y `reason`; ninguna operación sale con `stale` ni con campos de obsolescencia (U16).
- F2-A6. Un hallazgo cerrado por decisión no marca ninguna tarjeta y no aparece como activo; un hallazgo de fase aparece con `accredited`/`phase_accredited` verdaderos solo si la task y la fase existen y el plan es legible.
- F2-A7. Los `blockers` y `action` coinciden con `status` en los fixtures donde `status` es válido (intersección), y los casos donde `status` falla están caracterizados aparte.
- F2-A8. Un borrador ya congelado no aparece en `opening`; uno abierto aparece con título y `mtime`.
- F2-A9. `snapshot` repetido ≥ 20 veces no escribe en ningún sitio (incluido `operations/`).
**Entorno del usuario:** ninguno.
**Estimación:** 3–5 jornadas.

#### F3 · DSDD: coherencia, rendimiento y robustez — *repo: DSDD*

**Dependencias:** F2 OK técnico; S6 de F0.
**Alcance:** huella con **rama de integración configurada de cada repo (nombre y SHA, docs incluido)**, refs `refs/heads/dsdd/*` y `refs/dsdd/*`, y estado (`products.json`, `product-branches.json`, `operations/*.json`, `drafts/<clave>/*.json` con nombre, tamaño y `mtime_ns`); **SHA fijados al inicio del intento** y lecturas contra esos SHA; reintentos hasta N; caché solo dentro del intento y con clave (repo, argumentos, entrada, SHA), invalidada al reintentar; concurrencia acotada (≤ 8) con presupuesto total, cancelación y recogida de procesos hijos al agotar el plazo; `stable` definido como ausencia de cambio observado; **herramienta de medición** (no parte de la suite por defecto) que registra todos los intentos con reloj monotónico; **subfase F3b opcional** de optimización de `status` (§5.5) con su propia puerta de OK.
**Fuera de alcance:** el visor; la medición de aceptación del ciclo completo (F6).
**Entregables:** coherencia y concurrencia en `snapshot`; herramienta de medición; pruebas con barrera determinista; documentación; (F3b) cambio mínimo de `status` y prueba de caracterización, o constancia de que se separa.
**Verificaciones:** G1 completo; G2: barreras deterministas (avance de la rama de integración **distinta del HEAD** del checkout, alta/baja de refs de task, escritura de `operations/` y `drafts/`, sustitución y borrado de ficheros de estado), agotamiento de reintentos, timeout con procesos hijos, ausencia de caché entre intentos; medición de `snapshot` en la mezcla de E19.
**Criterios de aceptación:**
- F3-A1. G1 completo sin regresiones; pruebas nuevas en verde, sin intermitencias en ≥ 3 ejecuciones.
- F3-A2. Con una barrera que hace avanzar **una rama de integración distinta de HEAD** entre la lectura y la verificación, el intento se declara inestable y se reintenta; si el avance persiste en todos los intentos, la salida lleva `consistency.stable = false` y éxito (no necesariamente parcial).
- F3-A3. Las pruebas de alta, baja y sustitución de refs y de ficheros de estado detectan el cambio (`stable=false` o reintento) o, si no es detectable (ABA, escritura entre lecturas), están documentadas como límite con una prueba que lo demuestra.
- F3-A4. Al agotar el plazo no queda ningún proceso `git` hijo vivo (comprobado por PID) y la salida es un error de ciclo reintentable, no un JSON truncado.
- F3-A5. Una prueba demuestra que ninguna caché cruza intentos ni se indexa por ref móvil.
- F3-A6. Medición con el método de §3.4 para `snapshot` solo, en la mezcla de E19, ≥ 30 ejecuciones consecutivas: **todas ≤ 10 s y mediana ≤ 8 s**, con resultados crudos, máximo, condiciones (incluido commit limpio o `dirty_hash`) y fixture identificados. Si no se alcanza, la fase es KO por rendimiento y, tras el tope de iteraciones, se escala al usuario con los datos (U15: «si viable»).
- F3-A7. (F3b, solo si se hace) la prueba de caracterización de `status` antes/después da salida idéntica en todos los fixtures, incluidos errores; si hay una sola diferencia, F3b se separa (§5.5).
**Entorno del usuario:** ninguno obligatorio; la repetición en una **segunda sesión** (otro arranque de la máquina o carga distinta) se acordará con el usuario si el validador no puede producirla.
**Estimación:** 2–4 jornadas (+0,5–1 si se hace F3b).

#### F4 · Visor: repo y núcleo — *repo: DSDD-Visual*

**Dependencias:** F3 OK técnico (commit de DSDD fijado en `compat/dsdd.json`).
**Alcance:** esqueleto del repo (`pyproject.toml`, `src/dsdd_visual/`, `tests/`, `CLAUDE.md`/`AGENTS.md` propios); localización del harness y del producto con informe de error (§7.3); ejecución de `snapshot` con `PYTHONDONTWRITEBYTECODE=1`, límites de tiempo y tamaño; validación mínima del esquema (versión y claves obligatorias) y rechazo con conservación de la vista; **fusión por unidad de reemplazo** (§5.7) con `read_at`; ciclo sin solapamiento, backoff, «ciclo lento»; servicio HTTP en `127.0.0.1` con `/api/snapshot` y recurso de refresco inmediato; configuración (§7.4); instalación (`uv tool install --editable`). **Sin interfaz gráfica todavía** (página mínima de estado).
**Fuera de alcance:** tablero y vistas (F5).
**Entregables:** código, suite G3 (sin navegador), `compat/dsdd.json`, pruebas del servicio.
**Verificaciones:** G3 (unittest del visor); una **prueba extremo a extremo** con un fixture real de DSDD y el `snapshot` real; G1 del harness reejecutado solo para confirmar que el SHA de DSDD no cambió (no se modifica DSDD en esta fase).
**Criterios de aceptación:**
- F4-A1. La suite G3 pasa en una instalación limpia del visor; comandos y salidas en `evidencia/`.
- F4-A2. Fusión: tests para primer arranque sin datos previos, fallo localizado de una task (se conserva su última etapa con `read_at`), recuperación, **desaparición** (ausente con lectura correcta se elimina; ausente con lectura fallida se conserva), cambio de identidad de producto o proposal (vista anterior conservada), `findings` fallido (etapa actual y bloqueos desconocidos) y `tasks` fallido (última etapa con antigüedad); sin mezclar datos de unidades distintas.
- F4-A3. Un ciclo fallido conserva la vista anterior; un esquema de versión no soportada se rechaza **antes** de fusionar; instantáneas con duplicados de clave se rechazan.
- F4-A4. Nunca hay dos ciclos a la vez (prueba con un `snapshot` lento simulado); el intervalo es configurable; el backoff crece hasta 60 s ante errores permanentes y vuelve al intervalo tras un éxito; el refresco inmediato no inicia un ciclo si hay uno en curso.
- F4-A5. Seguridad del servicio: solo `127.0.0.1` (no existe opción de otro host), `Host` con puerto y `Origin` validados, `Origin` ausente tratado según la política documentada, métodos distintos de `GET` → 405, rutas fuera de las previstas → 404, sin listado de directorios, límites de tiempo y de tamaño del subproceso y de la respuesta; cada punto con una prueba.
- F4-A6. Informe de error: contiene todos los elementos de §7.3, está escapado y con límites de longitud; las pruebas E13/E14/E15 lo producen.
- F4-A7. La prueba extremo a extremo (fixture real + `snapshot` real) muestra en `/api/snapshot` las tasks y el estado esperados y no escribe en ningún repo ni en el estado de DSDD.
- F4-A8. `uv tool install --editable` y `dsdd-visual` funcionan desde una carpeta de producto de prueba sin argumentos (A1).
**Entorno del usuario:** ninguno obligatorio.
**Estimación:** 2–4 jornadas.

#### F5 · Visor: vista web — *repo: DSDD-Visual*

**Dependencias:** F4 OK técnico; **resultado manual de S1 del usuario (F0)**.
**Alcance:** tablero (columnas fijas, lanes repo→proposal, tarjetas con avisos separados, texto breve y completo desplegable), zonas (apertura, requiere atención, hallazgos globales), resumen global, barra de estado, `sticky`, desplazamiento horizontal y vertical, vista compacta, seguridad de salida (`textContent`, CSP, `nosniff`), «Actualizar ahora». **Sin sobrescritura de columnas.**
**Fuera de alcance:** filtros, historial, acciones.
**Entregables:** HTML/CSS/JS, pruebas de navegador automatizadas (G3-navegador), protocolo manual para el usuario.
**Verificaciones:** G3 completo; G3-navegador sobre navegador común: DOM y accesibilidad básica (roles, nombres, contraste mínimo medido), texto hostil, estados parciales y desconocidos, actualización viva, desplazamiento horizontal y vertical con comprobación geométrica, cabeceras `sticky`, viewports 600/900/1400; capturas como evidencia de regresión (no oráculo único); **Orca automatizado** (CLI de navegador: abrir, snapshot, viewport, scroll, captura, errores de consola); una prueba extremo a extremo con DSDD real.
**Criterios de aceptación:**
- F5-A1. G3 completo (incluido navegador) en verde, sin intermitencias en ≥ 3 ejecuciones.
- F5-A2. Un título, motivo, hallazgo y pregunta con `<script>`, comillas y marcado aparecen como texto literal; la respuesta lleva CSP y `nosniff`; ningún `innerHTML` en el código de la vista (comprobado por búsqueda y por prueba).
- F5-A3. A 600, 900 y 1400 px: el tablero tiene desplazamiento horizontal y vertical (`scrollWidth > clientWidth` cuando procede y desplazamiento efectivo), cabeceras de columna y etiquetas de lane permanecen visibles al desplazar, y no hay desbordamiento horizontal de la página fuera del contenedor del tablero.
- F5-A4. Cada tipo de aviso (dependencia, bloqueo registrado, sin clasificar, bloqueos desconocidos, espera de usuario, hallazgo de fase) tiene prueba de presencia, texto breve ≤ 140 caracteres, texto completo al desplegar y marca visual distinta; `actor` no se muestra como quien espera; toda espera muestra su edad y ninguna se atenúa ni agrupa por antigüedad.
- F5-A5. Zonas, resumen y sprints (etiqueta, `integradas/total`, «listo para probar», grupo implícito, explicación con cancelada) coinciden con la instantánea en los fixtures E1–E12, E20–E23; datos desconocidos se cuentan aparte, no como cero.
- F5-A6. Con componentes caídos la barra muestra estado parcial/fallido, última lectura completa y edad viva; la vista no queda vacía.
- F5-A7. En Orca (CLI): pestaña abierta con la URL local, snapshot y capturas a los tres anchos sin errores de consola; o constancia razonada de lo que la CLI no puede hacer.
- F5-A8. Existe una sola prueba extremo a extremo con DSDD real; los casos combinatorios se prueban en su capa (no se repiten en el navegador).
**Entorno del usuario:** `PENDIENTE-USUARIO`: apariencia y ergonomía finales, panel de Orca real al ≥ 50 %, desplazamiento con trackpad, persistencia deseable de la pestaña (§12.8).
**Estimación:** 3–6 jornadas.

#### F6 · Aceptación integral — *repos: ambos (solo lectura salvo correcciones por enmienda)*

**Dependencias:** F5 OK técnico.
**Alcance:** medición de aceptación del ciclo completo (§3.4); instalación limpia y offline en frío; prueba de A4 con un agente sin contexto; ejecución de todos los escenarios E0–E27 en su capa; repaso de limitaciones; informe de aceptación.
**Entregables:** `docs/fases/F6/informe-aceptacion.md` con resultados crudos, condiciones y estado de cada criterio A1–A27 (cumple / no cumple / no verificado / pendiente del usuario).
**Verificaciones:** G1, G2 y G3 completos sobre los SHA finales; medición de §3.4; auditoría independiente final por un agente distinto del implementador.
**Criterios de aceptación:**
- F6-A1. G1, G2 y G3 completos en verde sobre los SHA registrados en `compat/dsdd.json` y el HEAD del visor.
- F6-A2. Medición de aceptación realizada con el método de §3.4 (≥ 30 ciclos consecutivos **por sesión**, ≥ 2 sesiones, percentil nearest-rank, máximo, fallos y denominador); publicada **sea cual sea** el resultado; si el p95 > 10 s se declara frescura real y motivo, y el criterio A17 consta como «no cumple» sin maquillarlo.
- F6-A3. Instalación en un entorno limpio (caché de `uv` vacía): arranque desde una carpeta de producto de prueba; después ejecución con `--offline`; resultados registrados.
- F6-A4. Una sesión de agente sin contexto previo recibe solo el informe de error de E13, E14 y E15 y localiza la causa (transcripción en `evidencia/`).
- F6-A5. Cada criterio A1–A27 consta con su estado y su evidencia; los no verificables por entorno figuran como pendientes del usuario, no como cumplidos.
- F6-A6. No existe ningún criterio «cumple» sin evidencia enlazada.
**Entorno del usuario:** `PENDIENTE-USUARIO`: A24 manual (panel ≥ 50 %, trackpad, captura), instalación con red real, y la decisión de integrar la rama de DSDD.
**Estimación:** 1,5–3 jornadas.

### 12.7 Estado del ciclo

Se mantiene en `docs/fases/estado.md`, escrito por el coordinador solo a partir de los informes.

| Fase | Estado | Iteración | SHA validado | Informe de validación |
|---|---|---|---|---|
| F0 | En detalle: [`fases/F0/plan.md`](fases/F0/plan.md); sin implementar ni validar | — | — | — |
| F1 | En detalle: [`fases/F1/plan.md`](fases/F1/plan.md); sin implementar ni validar (requiere el cierre de F0 por el coordinador) | — | — | — |
| F2 | No iniciada | — | — | — |
| F3 | No iniciada | — | — | — |
| F4 | No iniciada | — | — | — |
| F5 | No iniciada | — | — | — |
| F6 | No iniciada | — | — | — |

**Total estimado F0–F6: 15–29 jornadas** (suma de los rangos de fase: 1,5+2+3+2+2+3+1,5 = 15; 3+4+5+4+4+6+3 = 29), más 0,5–1 de F3b si se hace. Sustituye al 12–24 de la v3: aquella cifra no incluía de forma explícita la validación independiente, las correcciones, la estabilización de pruebas, la automatización de navegador ni la validación en Orca (C-09). Sigue siendo una hipótesis de baja confianza que se reestimará con los tiempos reales de F0 y tras F1 (§12.9).

### 12.8 Qué requiere el entorno del usuario

| Verificación | Por qué no se automatiza | Cuándo | Evidencia exigida |
|---|---|---|---|
| Panel de Orca real al ≥ 50 % de la pantalla | Depende de la disposición real de la ventana del usuario | Antes de F5; revisión en F6 | Versión de Orca, ancho real del panel (px y % de pantalla), pasos, captura |
| Desplazamiento con trackpad en ambos ejes | Un gesto físico; la CLI solo simula scroll | Antes de F5; F6 | Descripción del gesto, resultado, captura/vídeo |
| Apariencia y ergonomía finales | Juicio humano | F5, F6 | Conformidad o lista de ajustes |
| Persistencia de la pestaña tras reiniciar Orca | Deseable, no requisito; depende del entorno | F0/F6 | Resultado observado |
| Producto DSDD real válido (O6) | No existe hoy en la máquina | Opcional, F6 | Medidas y observaciones |
| Red para descargar un navegador de pruebas, si se elige Playwright | Descarga de binarios | F5 | Autorización y resultado |
| Autorización de ramas, worktrees y commits en DSDD y DSDD-Visual | Cambia repos del usuario | Antes de F0 | **Concedida** para ramas, worktrees y trabajo reversible; commits solo si son necesarios |
| Integración de la rama de DSDD en su `main` | Publicación en su repo | Tras F3 o F6 | Decisión del usuario |

Hasta que el usuario aporte la evidencia, estos criterios constan como `PENDIENTE-USUARIO`; ninguna fase se declara «OK completo» con ellos abiertos.

### 12.9 Reestimación

Cada fase registra su tiempo real (detalle, implementación, validación, iteraciones). Se reestima el total tras F0 y tras F1 (primer corte vertical productor), y de nuevo tras F4 (primer corte vertical consumidor), publicando la diferencia con el rango anterior.

### 12.10 Dependencias externas

| Dependencia | Uso | Riesgo |
|---|---|---|
| Checkout de DSDD y su evolución | `snapshot` | Cambios en curso (plan de consolidación; otra worktree en `simplify-audit`); contrato experimental versionado y SHA fijado lo mitigan |
| Python ≥ 3.11, `uv`, `git` | ejecución | Disponibles hoy (`uv` en `/opt/homebrew/bin/uv`) |
| PyYAML 6.0.3 (del harness) | DSDD | El visor no lo necesita |
| Navegador de Orca (CLI de navegador) | vista y validación automatizada | S1 |
| Playwright (solo desarrollo; opcional) | pruebas de navegador alternativas | Descarga de navegadores; la elección entre Playwright y la CLI de Orca se decide en el detalle de F5 |
| Agentes Claude, Codex y OpenCode en Orca | ciclo de fases | Disponibles hoy según `orca agent installed` |

---

## 13. Riesgos

| # | Riesgo | Prob. | Impacto | Mitigación |
|---|---|---|---|---|
| R1 | Real > fixtures: más refs/hallazgos elevan el ciclo | Media | Alto | Presupuesto de diseño 5 s frente al objetivo de 10 s; medición de aceptación (§3.4) con refs; concurrencia opcional; si no es viable se declara la frescura real |
| R2 | Optimizaciones cambian la semántica respecto a `status` | Media | Alto | Test de equivalencia en todos los fixtures |
| R3 | Contrato experimental cambia, o cambian los formatos internos que `snapshot` lee (borradores, registros de operación, no documentados en `workflow.md`) | Alta | Medio | Versión de esquema; visor rechaza versiones no soportadas; golden de A21 incluye esos formatos |
| R4 | La huella de coherencia no detecta todas las carreras (rama de integración, ABA, escritura entre lecturas) | Media | Medio | Huella con ramas de integración y SHA fijados, reintentos, `stable` = ausencia de cambio observado (no atomicidad), barreras deterministas en F3, límites documentados, S6 |
| R5 | La pestaña de Orca no persiste o no cabe | Media | Medio | S1; abrir con comando; vista compacta |
| R6 | Falsa seguridad por esperas no registradas (aprobación de integración) | Alta | Medio | Texto fijo visible en la zona de atención; no se muestra "sin espera" |
| R7 | Operaciones abandonadas parecen espera actual | Media | Medio | Se muestra su edad; **no hay clasificación automática de obsoletas** (decisión del usuario, U16): el riesgo residual se acepta |
| R8 | Información sensible expuesta | Baja | Medio | `127.0.0.1`, validación, sin acciones |
| R9 | Modificar DSDD sin plan propio | Media | Medio | Los cambios a DSDD se hacen en una rama y worktree dedicadas con el bucle de §12; el plan detallado de cada fase precede a la implementación; integrar en `main` queda para el usuario |
| R12 | La optimización de `status` altera su comportamiento | Baja | Alto | Solo si es acotada y con prueba de caracterización antes/después; si no, se separa (§5.5) |
| R13 | Exposición de datos sensibles por el servicio local | Baja | Alto | Solo loopback sin opción de host, validación de `Host`/`Origin`, límites y escape (§10, F4-A5) |
| R14 | El bucle de fases se degrada: validador anclado en el implementador, pruebas debilitadas, aprobación sin evidencia | Media | Alto | Validador independiente que reejecuta; puerta de OK objetiva (§12.3); lectura del informe del implementador después de su propia comprobación; criterios sin evidencia = «no verificado» |
| R15 | Las fases se secuencian y un defecto de contrato aparece tarde | Media | Medio | Fases de enmienda `Fn.a` con revalidación de ambos repos (§12.5); `compat/dsdd.json` |
| R10 | Ilegibilidad con muchas tasks | Media | Medio | Zonas plegables, compacto; escala mayor solo medida |
| R11 | Un componente inaccesible muestra datos viejos que parecen vigentes | Media | Alto | Antigüedad visible por componente; marca de desactualizado |

---

## 14. Limitaciones explícitas de la primera entrega

1. No se detecta la espera de **aprobación de integración** (DSDD no la registra; U4). Una confirmación de delivery pendiente se muestra como bloqueo genérico (`blocked`) con motivo breve; **no se distingue como confirmación** porque no se persiste la causa (U14).
2. `waiting-role` se muestra como rol pendiente, no como espera del usuario.
3. Sin explicación de reinicios ni historial; solo la etapa actual (U6).
4. La fase actual solo aparece en `implementing` con plan legible.
5. Sin nombre de agente ni actividad de sesión por task (S7 puede cambiarlo).
6. Sin resultados de pruebas de deliver ni de intentos de suite.
7. Sin filtros, historial, acciones ni multiproducto.
8. La instantánea puede ser parcial o `stable=false`; el visor lo indica.
9. Un componente inaccesible muestra su última información con antigüedad, no datos nuevos; si falla `findings`, los bloqueos se muestran como desconocidos aunque la etapa sea actual.
10. Rendimiento: validado en fixtures sintéticos en una máquina; no en un producto real.
11. `product.yaml` se interpreta como lo hace DSDD (rama de integración).
12. Las esperas se muestran con su edad, sin marca de obsoletas: una espera abandonada solo se distingue de una reciente por esa edad (U16).
13. Apariencia, ergonomía, trackpad y panel real de Orca ≥ 50 % solo los verifica el usuario (§12.8); la automatización cubre geometría, DOM y la CLI de Orca.
14. `stable=true` significa ausencia de cambio observado, no atomicidad (§5.3).

---

## 15. Criterios de aceptación

Verificables sobre fixtures salvo indicación.

**Arranque**
- A1. Desde la carpeta de un producto detectable, un comando levanta el visor sin argumentos.
- A2. Con cero o varios candidatos, termina con código ≠ 0 y un informe con lo buscado, lo encontrado y cómo corregirlo; no elige uno.
- A3. Tras identificar el producto, un fallo del harness o un error permanente no termina el servicio: se muestra el informe y se reintenta (backoff en permanentes).
- A4. El informe inicial tiene los elementos de §7.3; **verificable**: una sesión de agente sin contexto previo recibe solo el informe de E13/E14/E15 y localiza la causa (prueba F6-A4).

**Solo lectura**
- A5. Antes/después de todos los escenarios y de N ciclos consecutivos, docs, repos, estado (incluido el número de ficheros de `operations/`) y checkout del harness son idénticos, salvo artefactos ignorados documentados; el único método HTTP aceptado es `GET`.

**Tablero**
- A6. Siete columnas fijas; estado desconocido → "Otros" con aviso.
- A7. Agrupación repo → proposal; identidad `proposal/id/repo`.
- A8. Todas las tasks activas, integradas y canceladas de proposals no entregadas; las entregadas desaparecen.
- A9. Cada tarjeta muestra ID, título, etapa, avisos con motivo breve y texto completo al desplegar; orden estable entre ciclos y reinicios.
- A10. Dependencia, bloqueo registrado, bloqueo sin clasificar, espera de usuario y hallazgo de fase son marcas visualmente distintas; `actor` nunca se muestra como quien espera.
- A11. Un hallazgo bloqueante de fase aparece junto a task y fase solo si ambas están acreditadas; si no, en la zona global.

**Zonas**
- A12. Aperturas solo con borrador no congelado ni entregado; si `drafts` falla, aviso con antigüedad (no "ninguna").
- A13. Operaciones que requieren atención en zona general con tipo, edad y motivo breve; asociación a task solo acreditada; una operación de `deliver` bloqueada se muestra como `blocked` genérico con motivo breve.
- A14. Toda espera u operación muestra su edad; ninguna se atenúa, agrupa, oculta ni rotula como obsoleta por razón de tiempo.
- A15. Sprints: etiqueta en la tarjeta; resumen por proposal con integradas/total y "listo para probar"; grupo implícito identificado; con task cancelada, explicación de una línea y no "listo".
- A16. Fases: "n/m"; `ready` como lista; fase actual solo si hay exactamente una lista, en `implementing` con plan legible; no se lee plan por `commit == null`.

**Rendimiento**
- A17. **Medición de aceptación (§3.4), distinta del spike:** con la mezcla de E19 (2 proposals, 40 tasks, 3–4 en `implementing`), el **ciclo completo** (lanzamiento hasta estado fusionado accesible, reloj monotónico), medido en **≥ 30 ciclos consecutivos por sesión en ≥ 2 sesiones** en condiciones estables (primer intento de coherencia, caché de SO caliente), tiene **p95 nearest-rank ≤ 10 s si es viable**; se registran todos los intentos, mediana, p95 por sesión y combinado, **máximo**, nº de ciclos > 10 s, **fallos y timeouts con su denominador** (cuentan como > 10 s) y las condiciones (máquina, SO, commits limpios o `dirty_hash`, fixture reproducible, refs, caché, carga); los resultados crudos se conservan. Un ciclo inestable puede exceder y se señala como "ciclo lento". Si el p95 no se alcanza, no se oculta: se declara la frescura real en la barra y el motivo. Las cifras del spike no cuentan. La medida de 2 × 50 se publica y no es requisito. El presupuesto de 5 s para `snapshot` es objetivo de diseño, no criterio. `snapshot` produce lo mismo que `status` en columnas, bloqueos de task y sprints (A21).

**Refresco y errores**
- A18. Intervalo configurable (10 s por defecto), nunca dos ciclos solapados; "ciclo lento" visible.
- A19. Barra con última lectura completa, edad en vivo e indicador de actualización.
- A20. Un fallo de `findings` mantiene la etapa actualizada y muestra "bloqueos desconocidos", nunca "sin bloqueos"; si falla `tasks`, se preserva la última etapa con su antigüedad. Lectura parcial: se mantiene la última información del componente fallido con su antigüedad y el error; alcance no identificado: se conserva la vista anterior completa marcada desactualizada; `stable=false` se marca.

**Contrato**
- A21. Tests de contrato y de equivalencia con `status` pasan contra el commit de DSDD anotado y fallan localizados si cambia el esquema.
- A22. La instantánea declara `schema.version` y `harness.commit`; el visor rechaza versiones no soportadas con un informe.

**Interfaz e instalación**
- A23. Sin `innerHTML`; CSP; `nosniff`; un título con `<script>` se muestra como texto (E27).
- A24. **Automatizado (G3-navegador y Orca):** a 600, 900 y 1400 px el tablero se desplaza en ambos ejes con comprobación geométrica y mantiene cabeceras y etiquetas de lane visibles; la pestaña de Orca se abre y se inspecciona con la CLI sin errores de consola. **Manual, entorno del usuario (`PENDIENTE-USUARIO`):** funciona en el panel real de Orca a ≥ 50 % de la pantalla, desplazamiento con trackpad y revisión de apariencia, con versión, ancho, pasos y captura (§12.8).
- A25. Instalación limpia documentada y probada con `uv`, incluido `--offline` tras warm-up desde caché vacía.
- A26. Ninguna IA ni red en funcionamiento normal.

**Entrega parcial**
- A27. Toda capacidad no entregada figura en §14 con su motivo.

---

## 16. Decisiones pendientes y cuestiones abiertas

**Del usuario**

- **P1 (resuelta).** El usuario **autorizó expresamente** ejecutar los ciclos secuenciales (Claude detalla, Codex implementa, OpenCode valida; avance solo tras OK) y no exige nueva aprobación para empezar F0 ni para ramas, worktrees y trabajo reversible. **No cubre** (sigue siendo decisión del usuario): integrar la rama de DSDD en su `main`, acciones irreversibles, ni la evidencia de §12.8, que debe aportar él. Esta autorización consta aquí por comunicación del coordinador, no por evidencia independiente.

**Resueltas en esta revisión (ya no son preguntas):** degradación si falla `findings` (U12), optimización de `status` condicional (U13, criterio en §5.5), no persistir causa de confirmación de `deliver` (U14), método de la medición de rendimiento (U15) y edad sin umbral de obsolescencia (U16).

**Menores** (el plan propone un valor por defecto; no bloquean el inicio)

- O1. `snapshot` como subcomando de `workflow.py` (recomendado) o script aparte.
- O2. Contar canceladas en `total` del sprint (propuesto: sí, anotadas).
- O3. Mostrar la `action` recomendada como texto neutro.
- O4. Indicador de agentes por workspace solo dentro de Orca (propuesto: no en el piloto).
- O5. Actualizar `~/Documents/CLAUDE.md` §6 y crear `CLAUDE.md`/`AGENTS.md` del repo.
- O6. Producto real de referencia: no existe hoy uno válido; ¿se preparará uno para validar rendimiento y datos reales?

---

## 17. Disposición de la auditoría v1 (A-01 a A-19)

Informe: [`auditoria-opencode.md`](auditoria-opencode.md). Cómo queda cada hallazgo en esta versión:

| ID | Sev. | Disposición |
|---|---|---|
| A-01 | crítico | **Medido y confirmado** en el spike (§3): 82,6 s en el objetivo. Resuelto por diseño: comando nuevo con `findings` una vez (§5.4). El rendimiento se verificará con A17. |
| A-02 | alto | A17 exige el ciclo completo en el objetivo o la frescura declarada; E19 mide ciclo y escala. |
| A-03 | alto | Contrato experimental versionado con `harness.commit`; clases C/I del plan v1 sustituidas por el contrato único de `snapshot`; golden y equivalencia (A21, A22). |
| A-04 | alto | `findings` en la instantánea; hallazgos de fase con acreditación (§6.3, E6b, A11). |
| A-05 | alto | La operación bloqueada de `deliver` existe y se muestra como `blocked` genérico; **sin `kind: confirmation`** por decisión U14 (§5.2, E21, A13). |
| A-06 | alto | Decisión del usuario: sin explicación de reinicios (U6); limitación en §14 y E22. |
| A-07 | alto | `PYTHONDONTWRITEBYTECODE=1`; A5 incluye el checkout del harness. |
| A-08 | medio | DSDD reutiliza `workspace.discover`; el visor solo lista candidatos para diagnóstico (§5.1, §7.3). |
| A-09 | medio | Lectura de plan por `state` (§6.7). |
| A-10 | medio | `textContent`, CSP, `nosniff`, E27, A23. |
| A-11 | medio | `uv run --offline` tras warm-up; A25. |
| A-12 | medio | **Parcial por decisión del usuario:** se muestran `updated_at` y `age_s`; la marca de obsoleta por tiempo propuesta por el auditor **no se adopta** (U16) (§6.4, E23, A14). |
| A-13 | medio | Errores transitorios y permanentes con backoff (§7.1, E15). |
| A-14 | medio | Matriz de trazabilidad (§11); A4 verificable con un procedimiento. |
| A-15 | medio | S2 hecho; estimaciones reestimadas (§12). |
| A-16 | bajo | E19 con T00–T99 y varias proposals. |
| A-17 | bajo | El orden lo emite DSDD con su procedencia. |
| A-18 | bajo | `subcommand` y `line` en operaciones. |
| A-19 | info | Un producto por instancia; `product.name` es un nombre, `product.root` la ruta. |

Cambios respecto a la v1: se sustituye el modelo de fuentes C/D/I del visor por un comando de DSDD; se fija el objetivo de 10 s con medida; se cierran D1 (web), D2 (nativa) y D3 (fuentes internas, ahora dentro de DSDD); se añaden coherencia concurrente, parcialidad por componente, edad de las esperas, hallazgos de fase y explicación de sprints cancelados; se retira la lectura de `product.yaml` y estado desde el visor.

---

## 18. Apéndice: fuentes consultadas

`DSDD/AGENTS.md`, `README.md`, `reference/data-model.md` (§2, §4.1, §4.3, §4.7, §4.13, §5), `docs/workflow.md`, `docs/hooks.md`, `reference/roles.md`, `skills/dsdd-status/SKILL.md`; `src/dsdd/queries.py`, `tasks.py`, `proposals.py`, `storage.py`, `workspace.py`, `cli.py`, `agents.py`, `deliver.py`, `git.py`, `version.py`; `orca skills get orca-cli` y `orca agent list`; los artefactos de `evidence/`.

---

## 19. Disposición de la auditoría v2 (B-01 a B-12)

> Las referencias a fases (F0–F5) y a estimaciones de §19 y §20.1 son las de la v2/v3; **la numeración y las estimaciones vigentes son las de §12.**

Informe: [`auditoria-opencode-v2.md`](auditoria-opencode-v2.md). Veredicto del auditor: apto con condiciones (0 críticos, 2 altos, 6 medios, 3 bajos, 1 info); disposición de A-01…A-19: 15 resueltos, 4 parciales (A-05, A-11, A-15, A-17). Sus mediciones coinciden con las del spike (±12 %). Los hallazgos nuevos eran correctos tras contrastarlos con el código y con el spike.

| ID | Sev. | Disposición |
|---|---|---|
| B-01 | alto | **Aceptado y resuelto por decisión del usuario (U14):** no se persiste la causa; el piloto muestra `blocked` genérico con motivo breve; sin `confirmation` (§5.2, §6.4, §14, A13, E21). |
| B-02 | alto | **Aceptado y resuelto por decisión del usuario (U12):** etapa actualizada, bloqueos desconocidos; si falla `tasks`, última etapa con antigüedad (§5.2, §7.2, E17, A20). |
| B-03 | medio | **Aceptado; error mío.** El fixture no tenía tasks en `implementing`. Corregido (§3.1); presupuesto de diseño 5 s; mezcla fijada en E19; **la medición de aceptación distinta del spike (§3.4) sigue pendiente** (F1/F4). |
| B-04 | medio | **Aceptado.** El orden real es alfabético; `snapshot` ordena por `opened` y luego ID de forma explícita, con prueba de fechas invertidas (§5.2). |
| B-05 | medio | **Aceptado.** Campo `resolved`, regla de decisiones en `findings`, escenario en E6b. |
| B-06 | medio | **Aceptado.** `phases.ready` y `current` solo si hay una; E20. |
| B-07 | medio | **Aceptado.** Registrar `snapshot` en `_read_only`/`_dispatch`; A5 cuenta ficheros de `operations/`. |
| B-08 | bajo | **Aceptado.** Fecha del borrador = `mtime`, documentado. |
| B-09 | bajo | **Aceptado.** 8–10 llamadas por intento y se incluye `drafts` en la huella. |
| B-10 | bajo | **Aceptado.** A17 y §3.4: ≥ 30 ciclos en ≥ 2 sesiones (decisión U15), condiciones anotadas, mediana/p95/máximo. |
| B-11 | medio | **Aceptado.** F1 incluye los cambios de harness fuera del comando (4–9 jornadas tras retirar la persistencia de causa, U14); total 12–24. |
| B-12 | info | **Aceptado.** Ciclos inestables pueden superar 10 s: "ciclo lento" y A17 en condiciones estables. |

### 19.1 Discrepancias y límites que se señalan

1. **Error corregido:** la etiqueta "3–4 en ejecución" del spike era incorrecta (B-03). La cifra de 82,6 s sigue siendo válida para el fixture medido, que no es la mezcla fijada ahora. Con la mezcla del auditor (4 en `implementing`) la variante deduplicada mide 4,4 s, por encima del presupuesto antiguo de 4 s: se elevó a 5 s, no se ocultó.
2. El auditor midió además arranque (`python` 0,08–0,11 s; `uv run --script --offline` 0,16–0,28 s, en caliente); **no se ha medido el arranque en frío ni sin red** (A25 sigue pendiente).
3. Las mediciones del spike y del auditor son de la misma máquina y de fixtures sintéticos; ningún producto DSDD real válido existe hoy en el equipo (O6).
4. El auditor modificó únicamente su informe (no verificado con herramientas independientes); los fixtures del auditor quedaron en un directorio temporal suyo.
5. Dos recomendaciones del auditor no se adoptaron por decisión del usuario: persistir `blocked_reason` (B-01) y marcar operaciones como obsoletas por tiempo (A-12). La recomendación sobre `status` (hacerlo si es pequeño) se adopta como criterio condicional (§5.5). P1 se resolvió después: el usuario autorizó ejecutar los ciclos (§16).
6. Este plan (v3) no ha pasado una tercera auditoría; los cambios de §19 y §20 se aplicaron sin revisión externa adicional.

---

## 20. Registro de cambios de la v3 y pendientes reales

### 20.1 Cambios respecto a la v2 (decisiones U12–U16)

| Decisión | Cambios aplicados |
|---|---|
| **U16 / U7: edad sin umbral de obsolescencia** | Eliminados `--stale-after`, el campo `stale`, la zona «obsoletas por tiempo», la decisión P2 (umbral de 12 h) y la opción O4 asociada; reescritos §5.1, §5.2, §6.4, §7.4, E23, A14, matriz de trazabilidad, R7, §14 (12), §17 (A-12) y §19. Se conservan `updated_at` y `age_s`. El texto de U7 se corrige: la v2 había interpretado la decisión como un umbral por tiempo. |
| **U12: fallo de `findings`** | Etapa (`tasks`) actualizada y bloqueos «desconocidos» (`blockers: null`, `blockers_incomplete`); si falla `tasks`, última etapa con antigüedad (§5.2, §6.2, §7.2, E17, A20, §19 B-02). P5 resuelta y eliminada. |
| **U13: optimización de `status`** | Nueva §5.5 con criterio de «acotado y probado» y alternativa de separarlo; prueba de caracterización (§11, 4b); riesgo R12; F5. P3 resuelta y eliminada. |
| **U14: sin causa estructurada de `deliver`** | Eliminado `kind: confirmation`; `deliver` bloqueado se muestra como `blocked` genérico con motivo breve (§5.2, §6.4, §14, E21, A13, A-05, B-01). P4 eliminada; F1 sin la persistencia de causa. |
| **U15: medición de rendimiento** | Nueva §3.4 que distingue el spike exploratorio de la medición de aceptación; A17 reescrito (≥ 30 ciclos, ≥ 2 sesiones, mediana/p95/máximo, condiciones); el spike se rotula exploratorio y sintético en §1, §3 y §7.1. |
| **Coherencia** | Corregida la referencia `A16` → `A17` en U2; el resto de P/O renumerado (queda solo P1 como decisión del usuario; O1–O6); corregida la suma de estimaciones: 11,5–24 → «12–24 jornadas» (la v2 decía 12–23 con rangos que sumaban 12,5–25). F1 pasa a 4–9 jornadas. |

La v2 completa queda en [`history/plan-dsdd-visual-v2.md`](history/plan-dsdd-visual-v2.md) y el informe `auditoria-opencode-v2.md` no se modifica: ambos conservan el texto histórico (incluido el umbral de obsolescencia) y no deben leerse como vigentes.

### 20.2 Concreciones propuestas por el plan, no dictadas por el usuario

Hay que confirmarlas o corregirlas antes de dar el plan por cerrado:

1. «**Repeticiones suficientes**» (U15) = ≥ 30 ciclos consecutivos **por sesión** en ≥ 2 sesiones separadas, p95 nearest-rank; el número y el método son propuesta del plan (C-05).
2. «**Acotado**» (U13) = los cinco puntos de §5.5 (a–e), incluida la cota de ≈ 1 jornada.
3. Valor de «**motivo breve**» = primera línea del texto, truncada a ~140 caracteres, con el texto completo al desplegar.
4. Presupuesto interno de 5 s para `snapshot` (objetivo de diseño, no criterio de aceptación).

### 20.3 Pendientes reales

| Pendiente | Estado |
|---|---|
| **Decisión de iniciar la implementación (P1)** | **Resuelta** (autorización expresa del usuario, comunicada por el coordinador). Sigue pendiente su decisión sobre integrar la rama de DSDD en `main`. No se ha modificado DSDD ni creado el repo del visor. |
| **Medición de aceptación del ciclo completo (§3.4)** | No existe: con 2 proposals, 40 tasks y 3–4 en `implementing`. Solo hay un spike exploratorio sin tasks en `implementing`. |
| Spikes de F0: S1 pestaña de Orca, S4 detección del harness y del producto, S5 estados de `deliver`, S6 lectura concurrente, S7 asociación de agentes | Sin ejecutar (S2 hecho). |
| Arranque en frío y sin red de `uv run --script` (A25) | Sin medir; el auditor midió solo en caliente. |
| Producto DSDD real válido para validar datos reales (O6) | No existe hoy. |
| Opciones menores O1–O5 | Con valor por defecto propuesto; sin confirmar. |
| Tercera auditoría independiente de la v3 | No realizada; los cambios de esta revisión no han sido revisados por nadie más. |
| Contraste de la v3 con el código del harness | Las afirmaciones nuevas (§5.5, §3.4) son de diseño; no se ha ejecutado ninguna comprobación adicional contra DSDD en esta revisión. |

### 20.4 Cambios de la v4 (auditoría Codex y fases ejecutables)

| Cambio | Dónde |
|---|---|
| §12 sustituida: de un calendario F0–F4 a **siete fases secuenciales F0–F6** con bucle Claude → Codex → OpenCode, puerta de OK objetiva, manejo de fallos, retroalimentación, repos y coordinación, estado del ciclo y verificaciones del entorno del usuario | §12 |
| Estimación: de 12–24 a **15–29 jornadas** (incluye validación independiente, correcciones, estabilización, automatización de navegador y Orca; C-09) | §1, §12.7 |
| Huella de coherencia con ramas de integración configuradas, SHA fijados, `stable` ≠ atomicidad, invariantes de caché y concurrencia | §5.3, §5.4 (C-01, C-07) |
| Esquema ejecutable, evolución y `dirty_hash`; fronteras de error, unidades de fusión y matriz de invalidación (`action: null` con bloqueos desconocidos) | §5.6, §5.7 (C-02, C-03, C-06) |
| Seguridad: sin opción de host, `Host` con puerto, `Origin`, límites; «Actualizar ahora» definido como `GET` interno | §7.1, §7.4, §10 (C-04) |
| Pruebas: grupos G1/G2/G3/Orca/E2E con comandos y propiedad por capa; A24 dividido en automatizado y manual | §11, §15 (C-08) |
| Medición de rendimiento: ≥ 30 por sesión, nearest-rank, fallos en el denominador, reloj monotónico, fixture reproducible, medidas auxiliares no requisito | §3.4, A17 (C-05) |
| Columnas fijas sin sobrescritura; E24 separado en tres casos | §7.4, §11 (C-09, C-07) |

### 20.5 Pendientes reales tras la v4

Se mantienen los de §20.3 y se añaden: la **primera ejecución del ciclo** (F0) no ha empezado; no hay `docs/fases/` ni `estado.md` creados (se crean al iniciar); el repo del visor no tiene commits; la regla de **«acotado»**, los umbrales de F3-A6 (todas ≤ 10 s, mediana ≤ 8 s), y la asignación fija de agentes por paso son propuestas del plan sin confirmar (el tope fijo de 3 KO se retiró por decisión del usuario); no se ha comprobado que el CLI de Orca permita fijar un viewport o desplazar de forma reproducible en el entorno del usuario (lo verifica F0-A6); y esta v4 **no ha sido validada por un tercero**.

---

## 21. Disposición de la auditoría de Codex (C-01 a C-09)

Informe: [`auditoria-codex-v3.md`](auditoria-codex-v3.md) (sobre la v3; no ejecutó la suite ni mediciones nuevas). Cada hallazgo se contrastó con el código de DSDD (checkout `8b2a58b`); no reabre ninguna decisión del usuario.

| ID | Sev. | Contraste con DSDD | Disposición en la v4 |
|---|---|---|---|
| C-01 | alto | **Confirmado:** `Repo.head()` resuelve `self.branch`, la rama de integración configurada (`workspace.py:19-20`, asignada en `workspace.py:120-121`); `status` lee `product.docs.head()` y `repo.head()`. Una huella con el HEAD del checkout no vería su avance. | Huella con nombre y SHA de la rama de integración de cada repo, SHA fijados al inicio, barrera determinista en F3 (§5.3, F3-A2). |
| C-02 | alto | **Confirmado:** `action` solo se calcula sin bloqueos (`queries.py:79-88`); sprints comparten estados (`queries.py:21-43`). El esbozo permitía `action` con `blockers_incomplete`. | Unidades de reemplazo, matriz de invalidación, `action: null` (§5.7; F2-A2, F2-A3, F4-A2). |
| C-03 | alto | **Confirmado:** `findings` lanza `Blocked` ante ID ambiguo (`proposals.py:367-371`); `Store.operations` sin aislamiento por registro (`storage.py:151-168`); `cli.main` genera error global (`cli.py:319-333`). | Fronteras de error por fuente y alcance; excepción de programación = código 4; equivalencia solo en la intersección (§5.1, §5.7; F1-A4, F1-A5, F2-A4). |
| C-04 | alto | **Confirmado en el plan:** §7.4 permitía `--host` y §10 exigía `127.0.0.1`; el informe incluye rutas, comandos y salidas. | Sin opción de host; `Host` con puerto y `Origin`; límites; botón definido como `GET` interno; límite asumido del mismo usuario (§7.1, §7.4, §10; F4-A5). |
| C-05 | medio | **Confirmado** (método de A17 incompleto). | ≥ 30 por sesión, nearest-rank por sesión y combinado, fallos en el denominador, reloj monotónico, fixture reproducible, medidas auxiliares no requisito (§3.4, A17, F6-A2). Se mantiene el carácter exploratorio de 3,6–4,4 s y 0,6 s. |
| C-06 | medio | **Confirmado:** el esquema era un esbozo y `commit`/`local_changes` no identifican contenido modificado. | Esquema ejecutable único, evolución, rechazo de duplicados, `dirty_hash` (§5.6; F1-A3, F1-A7). |
| C-07 | medio | **Confirmado:** `GIT_OPTIONAL_LOCKS=0` (`git.py:16-20`) no hace transaccionales varias lecturas; E24 mezclaba `stable=false` con parcialidad. | Caché por intento con SHA en la clave, tope de concurrencia, cancelación de hijos, E24 en tres casos (§5.3, §5.4.6, §11; F3-A4, F3-A5). |
| C-08 | medio | **Confirmado:** la suite real es `unittest` (README: `PYTHONPATH=src python -m unittest discover -s tests -v`; 25 ficheros `test_*.py`); la v3 solo exigía G1 para la optimización de `status`; A24 era solo manual. | Grupos G1–G3, Orca y E2E con comandos y propiedad por capa; G1 en toda fase que cambie DSDD; A24 dividido (§11, §12.8, A24). |
| C-09 | medio | **Confirmado:** la suma de la v3 no cubría validación, estabilización ni navegador; §7.4 permitía sobrescribir columnas fijas. | 15–29 jornadas con reestimación por fase (§12.7, §12.9); columnas fijas (§7.4). |

### 21.1 Discrepancias y límites que se señalan

1. Las líneas citadas por Codex se contrastaron en su mayoría con el código; no se reejecutó ninguna medición ni la suite en esta revisión.
2. El auditor no midió nada: «viabilidad» y «equivalencia» siguen siendo hipótesis hasta F3 y F6.
3. Su recomendación sobre mantener fuera la clasificación de obsoletas coincide con la decisión U16 y no se adoptó la de la auditoría anterior.
4. Se discrepa en un punto menor: la auditoría trata «subcomando, esquema, herramienta de navegador, percentil, caché» como decisiones de ingeniería; el plan las deja a cada fase **con criterio de aceptación**, no al azar (§12.6).
5. Lo que el plan **no** puede declarar: que F0–F6 sean viables en 15–29 jornadas, que el bucle evite regresiones, ni que ninguna fase esté aprobada.
