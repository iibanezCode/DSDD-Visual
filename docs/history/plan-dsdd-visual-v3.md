# Plan de DSDD-Visual (v3)

**Estado:** v3: integra las decisiones tomadas tras la segunda auditoría ([`auditoria-opencode-v2.md`](auditoria-opencode-v2.md), hallazgos B-01…B-12, §19) y el registro de cambios de §20. **No se ha implementado nada del producto ni se ha modificado DSDD; la decisión de iniciar la implementación no está tomada (§16, P1).** Hasta ahora solo se ejecutó un spike de rendimiento exploratorio con fixtures aislados.
**Fecha:** 5 de diciembre de 2026.
**Versiones anteriores:** [`history/plan-dsdd-visual-v1.md`](history/plan-dsdd-visual-v1.md) (4 de diciembre), [`history/plan-dsdd-visual-v2.md`](history/plan-dsdd-visual-v2.md) (5 de diciembre, antes de las decisiones de §2 U12–U16) y la auditoría v1 [`auditoria-opencode.md`](auditoria-opencode.md). El documento de origen [`dsdd-addon-visual.md`](dsdd-addon-visual.md) se conserva intacto y no es fuente de verdad.
**Harness examinado:** `/Users/igoribanez/Documents/Personal/DSDD`, commit `8b2a58b`, con cambios ajenos sin commitear (`docs/data-model-consolidation-plan.md`, directorio `dsdd/`), versión informada `0.1.0`.
**Evidencia:** [`evidence/status-probe/`](evidence/status-probe/) (sonda funcional) y [`evidence/perf-spike/`](evidence/perf-spike/) (rendimiento, con su README).

---

## 1. Resumen

DSDD-Visual será un monitor local de solo lectura de un producto DSDD, con tablero web. El trabajo se reparte en **dos piezas**:

1. **Un comando nuevo en DSDD** (Python) que emite una instantánea JSON completa para monitorización, con contrato interno experimental y versionado, lecturas con comprobación de coherencia y reintentos limitados, y respuestas parciales con errores estructurados. DSDD interpreta sus propias fuentes internas (borradores, registros de operaciones, fases, hallazgos).
2. **El visor DSDD-Visual** (repo independiente): consume esa instantánea, mantiene la última información válida por componente, y presenta el tablero.

Razón principal, medida en el spike exploratorio (§3): **`workflow.py status` actual tarda 82,6 s en un fixture sintético de 2 proposals × 20 tasks** y 479 s con 2 × 50, por un coste cuadrático en `proposals.findings`. Con los resultados del spike (y la comprobación del auditor), un comando nuevo que calcule los hallazgos una vez por proposal y deduplique las lecturas de git puede quedar en **~3,6–4,4 s** (7,1–8,1 s si solo se arregla `findings`) y **~0,6 s** sumando concurrencia en la parte de git; el objetivo de 10 s parece alcanzable, pero **solo con el comando nuevo (o un arreglo equivalente de `status`)**, no con lo que existe hoy, y **se verificará con una medición de aceptación distinta del spike** (§3.4, A17).

Estimación global: **12–24 jornadas** de trabajo asistido con confianza baja (§12), más una optimización opcional de `status` de 0,5–1 jornada si resulta acotada (§5.5).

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

El spike midió `status` y variantes en proceso sobre un fixture sin tasks en `implementing`. La **medición de aceptación** (que se hará en F1/F4, no existe todavía) será otra:

| Aspecto | Spike exploratorio (hecho) | Medición de aceptación (pendiente) |
|---|---|---|
| Qué se mide | `status` y variantes en proceso, git por separado | **Ciclo completo**: arranque del proceso, `snapshot`, validación/fusión del visor, publicación |
| Escenario | 2 × 20 con 1 integrada, 1 implementada, 2 planificadas; 0 en `implementing` | **2 proposals, 40 tasks, 3–4 en `implementing`** más la mezcla de E19 |
| Repeticiones | 5 (1 en 2 × 50) | **≥ 30 ciclos consecutivos**, repetidos en **al menos dos sesiones** separadas |
| Resultado | medianas y rangos | mediana, **p95 y máximo**, y cuántos ciclos superan 10 s |
| Condiciones registradas | parcialmente | máquina, SO, commit de DSDD y del visor, caché de SO (caliente), carga, número de refs y de hallazgos del fixture, versión de Python/`uv` |
| Objetivo | orientativo | **p95 ≤ 10 s si es viable**; si no lo es, se declara la frescura real y el motivo |

Las cifras del spike no se citan como resultado de aceptación.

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

`workflow.py [--root DOCS] [--state-dir S] --json snapshot [--attempts N]`. **El subcomando debe registrarse en `_read_only` y en `_dispatch` de `cli.py`** (`cli.py:134-139`, `cli.py:233-266`); de lo contrario cada ciclo escribiría un registro de operación en el estado (B-07). Código de salida 0 si hay instantánea (aunque parcial), 2/3/4 como el resto del harness si no hay forma de identificar el alcance (producto no encontrado, varios candidatos, manifiesto inválido), con `{"error", "exit_code"}` como hoy. La detección del producto reutiliza `workspace.discover` (registro, lectura de la rama de integración, error con varios productos), de modo que «arrancar desde la carpeta del producto» funciona como en el resto de DSDD.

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
- **Errores estructurados:** `{code, scope, message, retryable, component}`; un error de componente no hace fallar la instantánea.

### 5.3 Coherencia ante cambios concurrentes

`status` actual no toma locks y puede coincidir con una mutación. El comando calcula una **huella** (docs HEAD, HEAD de cada repo, refs `refs/heads/dsdd/*` y `refs/dsdd/*` por repo con un `for-each-ref`, y la lista con mtime de `<state>/operations` y de `<state>/drafts/<clave>`) antes y después de leer. Si difiere, repite hasta **N intentos** (por defecto 3). Si sigue inestable, emite la instantánea con `consistency.stable = false` y una advertencia, no un error. Con N=3 un ciclo inestable puede superar los 10 s (3 × ~4 s): se acepta, se muestra como "ciclo lento" y A17 se mide en condiciones estables (B-12). Los componentes de un mismo intento no se mezclan con otro intento. Coste: unas 8–10 llamadas git por intento con tres repos (~0,15 s) (B-09). **Límite honesto:** la huella no detecta una escritura que ocurra entre dos lecturas de componentes distintos que no cambie esos refs; se acepta y se documenta (S6 mide lo que sí se ve).

### 5.4 Rendimiento (requisitos de diseño)

1. Calcular `findings` **una vez por proposal** (no por task).
2. Deduplicar lecturas de git dentro del intento (el spike halló 250 distintas entre 5.355 en el escenario objetivo).
3. Lectura de blobs y refs por lotes (`for-each-ref`, `cat-file --batch`) cuando el perfil lo justifique; opcionalmente concurrencia de hasta ~8 procesos `git` (en el spike 250 llamadas pasaron de 3,9 s a 0,5 s; seguro porque las lecturas usan `GIT_OPTIONAL_LOCKS=0`).
4. Presupuesto: **mediana y p95 ≤ 5 s** en la mezcla de E19 (2 × 20 con 3–4 en `implementing`) en la máquina del spike; se mide también 2 × 50 y se publica sin exigirlo. Método de medida en A17.
5. Arranque: variable `PYTHONDONTWRITEBYTECODE=1` en el subproceso (el auditor comprobó que `uv run --script` crea `__pycache__` en el checkout del harness).

Equivalencia semántica: el comando debe producir, para columnas, bloqueos y sprints, **lo mismo que `status`** en todos los fixtures; un test compara ambos (§11).

### 5.5 Optimización de `status` (condicional, U13)

`status` es la consulta que usan hoy las skills y tarda ~83 s en el fixture del spike. Memoizar `proposals.findings` por proposal dentro de una llamada la bajó en el spike a 7,1–8,1 s (resultado exploratorio; sin margen frente a 10 s, y sin demostrar equivalencia). Criterio acordado:

- **Se hace dentro del trabajo de DSDD si el cambio es acotado y probado**, y mantiene el comportamiento. «Acotado» se concreta así: (a) se limita a evitar recomputaciones dentro de una misma llamada a `queries.status` (p. ej. caché de `findings` por proposal y, si hace falta, de `task_status`), sin cambiar formatos, orden, códigos de salida ni errores; (b) una **prueba de caracterización** compara la salida JSON completa de `status` antes y después en todos los fixtures de §11 (incluidos hallazgos ambiguos y error de hallazgos) y falla ante cualquier diferencia; (c) la suite existente de DSDD sigue pasando (`PYTHONPATH=src python -m unittest discover -s tests -v`); (d) se mide la mejora; (e) cabe en ≈ 1 jornada.
- **Si requiere más** (reordenar llamadas, tocar la semántica de `blockers`, cambiar formatos, o la prueba de caracterización revela diferencias), **se separa**: no entra en el piloto y se registra como mejora independiente (F5).
- `snapshot` **no depende** de esta optimización y su equivalencia se prueba contra el `status` vigente (original u optimizado).
- Es una modificación de DSDD y queda bajo la misma decisión de inicio que el resto (P1). No se ha tocado nada.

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

Un ciclo: ejecutar `snapshot`, validar `schema`, fusionar, publicar. Intervalo por defecto 10 s, configurable (`--interval`, variable, fichero de usuario). **Nunca dos ciclos a la vez.** El siguiente ciclo empieza `interval` después del inicio del anterior; si uno dura más, el siguiente empieza al terminar y se muestra "ciclo lento (N s)". Tiempo máximo por ciclo = máx(3 × intervalo, 30 s). Reintentos: los errores transitorios (proceso agotado por tiempo, instantánea inestable, error de git puntual) se reintentan cada ciclo; los permanentes y estables (manifiesto inválido, versión de esquema no soportada, producto no identificable) se muestran con su informe, con **backoff** (ciclos cada vez más espaciados hasta 60 s) y un botón de reintento inmediato. El ciclo de 10 s del requisito U2 incluye arranque del proceso, `snapshot`, normalización y publicación; el spike exploratorio midió 3,9 s para la parte de git del fixture sintético con las optimizaciones; la medición de aceptación está en §3.4.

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

Flags y variables: `--root`, `--dsdd`, `--state-dir`, `--interval`, `--host`/`--port`, `DSDD_STATE_DIR`. Fichero opcional de usuario `~/.config/dsdd-visual/config.toml`. Columnas por defecto internas, sobrescribibles. El visor nunca escribe en repos del producto ni en el estado de DSDD.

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

Escucha solo en `127.0.0.1`, solo `GET`, sin CORS, validación de `Host` y `Origin`. Sin autenticación porque no hay acciones ni escritura; los textos pueden contener información sensible del cliente y no salen del bucle local. Escape y CSP como en §8. No se escribe en repos, estado ni (salvo `PYTHONDONTWRITEBYTECODE`) en el checkout del harness.

---

## 11. Pruebas con fixtures aislados

Todo fixture se construye con el harness real (`build_fixture.py` es el punto de partida), en directorios temporales con `--root` y `--state-dir` explícitos; nunca se toca `~/.local/state/dsdd` ni un producto real. Se anota el commit del harness.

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
| E24 | Mutación concurrente durante la lectura: inestable → reintento → parcial |
| E25 | Componente inaccesible durante varios ciclos: el visor mantiene su última información con antigüedad |
| E26 | Alcance no identificado tras un ciclo bueno: se conserva la vista anterior |
| E27 | Título con `<script>` y marcado en motivos |

**Tipos de prueba:** (1) contrato de `snapshot` contra el harness real y golden del esquema; (2) **equivalencia con `status`** (columnas, bloqueos de task, sprints) en todos los fixtures; (3) no-escritura, incluyendo el checkout del harness (solo permitiendo artefactos ignorados documentados); (4) rendimiento en E19: medición de aceptación de §3.4 (≥ 30 ciclos en ≥ 2 sesiones, mediana/p95/máximo, condiciones) y medida publicada de 2×50 que no es requisito; (4b) **caracterización de `status`** antes/después si se aplica §5.5; (5) modelo y fusión del visor; (6) servicio (ciclos sin solapamiento, backoff, límites, solo `GET`, `Host`); (7) vista (DOM, capturas a 600/900/1400 px, scroll en ambos ejes, escape); (8) humo de arranque desde una carpeta de producto temporal.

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

## 12. Fases, estimaciones y dependencias

Jornadas de trabajo asistido por agente más revisión; rangos amplios, **confianza baja**.

| Fase | Contenido | Depende de | Estimación |
|---|---|---|---|
| **F0 · Spikes restantes** | **S1 pestaña de Orca (gate real de U3: se hace primero)**; S4 detección del harness y del producto (cwd, registro); S5 estados de `deliver` con confirmaciones (solo para describirlos; no se persiste causa); S6 lectura durante mutación concurrente; S7 asociación de agentes (≤ 1 j). *S2 (rendimiento) hecho.* | — | 1,5–3 |
| **F1 · DSDD `snapshot`** | Comando, fuentes internas, coherencia y reintentos, errores por componente, optimizaciones de §5.4, documentación del contrato, tests y equivalencia con `status` (E0–E12, E15–E24); **más cambios de harness fuera del comando (B-11):** bloqueos estructurados en `tasks`, registro en `_read_only`, regla de decisiones en hallazgos | F0 (S5, S6), P1 | 4–9 |
| **F2 · Visor: lector y servicio** | Ciclo, fusión por componente, vista anterior, backoff, informe de error, configuración, HTTP | F1 | 2–4 |
| **F3 · Vista web** | Tablero, tarjetas, zonas, resumen, barra de estado, scroll, ancho, escape | F1 (esquema), F2 | 3–6 |
| **F4 · Aceptación** | Extremo a extremo, instalación limpia (incluido `--offline`), **medición de aceptación de §3.4**, auditoría | F1–F3 | 1–2 |
| **F5 · Posterior (sin compromiso)** | Agentes, aprobación de integración visible y causa estructurada de confirmación de `deliver` (cambios de flujos), TUI, Docker, optimización de `status` si se separó (§5.5) | F4 | n/a |

Total F0–F4: **12–24 jornadas** (suma de rangos: 11,5–24; la v2 declaró 12–23, una suma incorrecta de sus propios rangos), más 0,5–1 jornada si se aplica §5.5. Factores: rendimiento real con datos reales (+2–4 si el producto tiene muchos refs), integración con Orca (+1–2), fidelidad de las optimizaciones (+1–2 por equivalencia).

### 12.1 Dependencias

| Dependencia | Uso | Riesgo |
|---|---|---|
| Checkout de DSDD y su evolución | `snapshot` | Cambios en curso (plan de consolidación); contrato experimental versionado mitiga |
| Python ≥ 3.11, `uv`, `git` | ejecución | Disponibles hoy |
| PyYAML 6.0.3 (del harness) | DSDD | El visor no lo necesita |
| Navegador de Orca u otro | vista | S1 |
| Playwright (solo desarrollo, opcional) | pruebas de vista | Peso; sustituible |
| `orca` CLI | abrir pestaña; indicador por workspace | Opcional |

---

## 13. Riesgos

| # | Riesgo | Prob. | Impacto | Mitigación |
|---|---|---|---|---|
| R1 | Real > fixtures: más refs/hallazgos elevan el ciclo | Media | Alto | Presupuesto de diseño 5 s frente al objetivo de 10 s; medición de aceptación (§3.4) con refs; concurrencia opcional; si no es viable se declara la frescura real |
| R2 | Optimizaciones cambian la semántica respecto a `status` | Media | Alto | Test de equivalencia en todos los fixtures |
| R3 | Contrato experimental cambia, o cambian los formatos internos que `snapshot` lee (borradores, registros de operación, no documentados en `workflow.md`) | Alta | Medio | Versión de esquema; visor rechaza versiones no soportadas; golden de A21 incluye esos formatos |
| R4 | Huella de coherencia no detecta todas las condiciones de carrera | Media | Bajo | Reintentos, `stable=false`, límite documentado, S6 |
| R5 | La pestaña de Orca no persiste o no cabe | Media | Medio | S1; abrir con comando; vista compacta |
| R6 | Falsa seguridad por esperas no registradas (aprobación de integración) | Alta | Medio | Texto fijo visible en la zona de atención; no se muestra "sin espera" |
| R7 | Operaciones abandonadas parecen espera actual | Media | Medio | Se muestra su edad; **no hay clasificación automática de obsoletas** (decisión del usuario, U16): el riesgo residual se acepta |
| R8 | Información sensible expuesta | Baja | Medio | `127.0.0.1`, validación, sin acciones |
| R9 | Modificar DSDD sin plan propio | Media | Medio | F1 y §5.5 requieren la decisión de inicio y la aprobación previa del plan de implementación en DSDD (P1) |
| R12 | La optimización de `status` altera su comportamiento | Baja | Alto | Solo si es acotada y con prueba de caracterización antes/después; si no, se separa (§5.5) |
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

---

## 15. Criterios de aceptación

Verificables sobre fixtures salvo indicación.

**Arranque**
- A1. Desde la carpeta de un producto detectable, un comando levanta el visor sin argumentos.
- A2. Con cero o varios candidatos, termina con código ≠ 0 y un informe con lo buscado, lo encontrado y cómo corregirlo; no elige uno.
- A3. Tras identificar el producto, un fallo del harness o un error permanente no termina el servicio: se muestra el informe y se reintenta (backoff en permanentes).
- A4. El informe inicial tiene los elementos de §7.3; **verificable**: una sesión de agente sin contexto previo recibe solo el informe de E13/E14/E15 y localiza la causa (prueba de F4).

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
- A17. **Medición de aceptación (§3.4), distinta del spike:** con la mezcla de E19 (2 proposals, 40 tasks, 3–4 en `implementing`), el **ciclo completo** (proceso, `snapshot`, fusión, publicación), medido en **≥ 30 ciclos consecutivos en ≥ 2 sesiones** en condiciones estables (primer intento de coherencia, caché de SO caliente), tiene **p95 ≤ 10 s si es viable**; se registran mediana, p95, **máximo**, número de ciclos > 10 s y las condiciones (máquina, SO, commits, refs, caché, carga). Un ciclo inestable puede exceder y se señala como "ciclo lento". Si el p95 no se alcanza, no se oculta: se declara la frescura real en la barra y el motivo. Las cifras del spike no cuentan. La medida de 2 × 50 se publica y no es requisito. El presupuesto de 5 s para `snapshot` es objetivo de diseño, no criterio. `snapshot` produce lo mismo que `status` en columnas, bloqueos de task y sprints (A21).

**Refresco y errores**
- A18. Intervalo configurable (10 s por defecto), nunca dos ciclos solapados; "ciclo lento" visible.
- A19. Barra con última lectura completa, edad en vivo e indicador de actualización.
- A20. Un fallo de `findings` mantiene la etapa actualizada y muestra "bloqueos desconocidos", nunca "sin bloqueos"; si falla `tasks`, se preserva la última etapa con su antigüedad. Lectura parcial: se mantiene la última información del componente fallido con su antigüedad y el error; alcance no identificado: se conserva la vista anterior completa marcada desactualizada; `stable=false` se marca.

**Contrato**
- A21. Tests de contrato y de equivalencia con `status` pasan contra el commit de DSDD anotado y fallan localizados si cambia el esquema.
- A22. La instantánea declara `schema.version` y `harness.commit`; el visor rechaza versiones no soportadas con un informe.

**Interfaz e instalación**
- A23. Sin `innerHTML`; CSP; `nosniff`; un título con `<script>` se muestra como texto (E27).
- A24. A 600, 900 y 1400 px el tablero es utilizable, con scroll en ambos ejes y cabeceras fijas; funciona en la pestaña de Orca a ≥ 50 % y en un navegador común (checklist manual con captura).
- A25. Instalación limpia documentada y probada con `uv`, incluido `--offline` tras warm-up desde caché vacía.
- A26. Ninguna IA ni red en funcionamiento normal.

**Entrega parcial**
- A27. Toda capacidad no entregada figura en §14 con su motivo.

---

## 16. Decisiones pendientes y cuestiones abiertas

**Del usuario**

- **P1. Decidir si se inicia la implementación** y aprobar el plan de implementación del comando en DSDD (nuevo subcomando, registro en `_read_only`, bloqueos estructurados, documentación del contrato, tests) y, en su caso, la optimización acotada de `status` (§5.5). **La decisión no está tomada; no se ha modificado DSDD ni se ha creado el repo del visor.**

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
5. Dos recomendaciones del auditor no se adoptaron por decisión del usuario: persistir `blocked_reason` (B-01) y marcar operaciones como obsoletas por tiempo (A-12). La recomendación sobre `status` (hacerlo si es pequeño) se adopta como criterio condicional (§5.5). **P1 (decidir el inicio) sigue abierta.**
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

1. «**Repeticiones suficientes**» (U15) = ≥ 30 ciclos consecutivos en ≥ 2 sesiones separadas; el número es propuesta del plan.
2. «**Acotado**» (U13) = los cinco puntos de §5.5 (a–e), incluida la cota de ≈ 1 jornada.
3. Valor de «**motivo breve**» = primera línea del texto, truncada a ~140 caracteres, con el texto completo al desplegar.
4. Presupuesto interno de 5 s para `snapshot` (objetivo de diseño, no criterio de aceptación).

### 20.3 Pendientes reales

| Pendiente | Estado |
|---|---|
| **Decisión de iniciar la implementación y aprobación del plan de implementación en DSDD (P1)** | **Abierta.** No se ha modificado DSDD ni creado el repo del visor. |
| **Medición de aceptación del ciclo completo (§3.4)** | No existe: con 2 proposals, 40 tasks y 3–4 en `implementing`. Solo hay un spike exploratorio sin tasks en `implementing`. |
| Spikes de F0: S1 pestaña de Orca, S4 detección del harness y del producto, S5 estados de `deliver`, S6 lectura concurrente, S7 asociación de agentes | Sin ejecutar (S2 hecho). |
| Arranque en frío y sin red de `uv run --script` (A25) | Sin medir; el auditor midió solo en caliente. |
| Producto DSDD real válido para validar datos reales (O6) | No existe hoy. |
| Opciones menores O1–O5 | Con valor por defecto propuesto; sin confirmar. |
| Tercera auditoría independiente de la v3 | No realizada; los cambios de esta revisión no han sido revisados por nadie más. |
| Contraste de la v3 con el código del harness | Las afirmaciones nuevas (§5.5, §3.4) son de diseño; no se ha ejecutado ninguna comprobación adicional contra DSDD en esta revisión. |
