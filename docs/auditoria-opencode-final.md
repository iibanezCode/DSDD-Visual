# Auditoría final independiente — DSDD Visual y `snapshot` de DSDD

**Fecha:** 5 de diciembre de 2026.
**Auditor:** OpenCode (revisión independiente; no participé en la implementación).
**Alcance:** visor `DSDD-Visual` (HEAD `3f7e6ee`, tras `01fd6c6`) y comando `snapshot` de DSDD (rama `main`, HEAD `e8cb909`; correcciones `3b7bd76` y `e8cb909` incluidas). Contrato fijado en `compat/dsdd.json` (`e8cb909ffaf7e65c1f9b10dc914e74c879b06f43`, esquema `0517fc…`), con `auditado: false` y `cierre: null`.

## Método y ejecuciones

1. Lectura completa del plan (`docs/plan-dsdd-visual.md`), del detalle F6 (`docs/fases/F6/plan.md`), del informe de aceptación y de la evidencia enlazada que se cita en este informe.
2. Lectura del código del visor (`src/dsdd_visual/*.py`, `static/*.js`, `index.html`), del productor (`DSDD/src/dsdd/snapshot*.py`, `git.py`, `cli.py`, `tasks.py`, `proposals.py`) y del contrato (`contract/schema.json`, `contract/examples`, `compat/dsdd.json`, `scripts/sync_contract.py`).
3. Ejecuciones permitidas:
   - Visor: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests` → **38 pruebas, OK, 3,222 s**.
   - DSDD, solo `snapshot`: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src ./.venv/bin/python -m unittest discover -s tests -p 'test_snapshot*.py'` → **46 pruebas, OK, 55,362 s**.
4. Reproducciones mínimas sin escritura: modelo JS con Node sobre los ejemplos del contrato (`contract/examples/partial/proposal.json`), validación de un `blockers:[null]` con `contract.validate`, y `python3 scripts/sync_contract.py --check`.
5. No se ejecutó la suite completa G1 de DSDD, ni navegador/Orca, ni instalación con red real, ni se leyó/tocó `~/.local/state/dsdd` ni ningún producto real. No se modificó ningún fichero salvo este informe.

## Veredicto global

**OK CON RESERVAS.** El núcleo funciona y las dos suites permitidas están en verde; no hay ningún hallazgo crítico de seguridad ni de escritura. La revisión de solo lectura, el confinamiento a loopback, la validación de `Host`/`Origin`/`Sec-Fetch-Site` y el uso de `textContent` son sólidos. Sin embargo, hay **dos hallazgos altos** (una propuesta ilegible se presenta como cero/vacío y el arranque abandona ante un fallo del primer ciclo), varios criterios de aceptación no cumplidos (**A3, A10, A16, A20, A21, A26, A27**) y huecos materiales en contrato y pruebas. No es defendible declarar «OK técnico» ni cerrar la entrega sin corregir lo alto y rehacer la evidencia afectada.

## Hallazgos por severidad

### Críticos

Ninguno. No se ha encontrado ejecución de código, escritura en producto/DSDD/estado, salida de loopback, CORS, `innerHTML` ni inyección de HTML.

### Altos

| ID | Hallazgo y evidencia | Impacto | Arreglo sugerido |
|---|---|---|---|
| **H-01** | **Una propuesta ilegible desaparece y se cuenta como cero.** `model.js:128-133` solo pinta zonas de operaciones, apertura, hallazgos y sprints; no hay zona de proposals. `model.js:137-140` cuenta tareas y sprints desde las listas, y `merge.py:56` marca la propuesta en error como `stale` incluso sin vista anterior. Reproducción con `contract/examples/partial/proposal.json` (propuesta `alpha` en `error`, `tasks: []`, `sprints` ausente): la página queda en «0 tareas · … Sprints listos: 0 …», sin lanes y sin el error de la propuesta. | Un fallo localizado de la fuente principal se presenta como producto vacío («0 tareas»), no como desconocido. Incumple el principio «null no es vacío» y A20/F4-A2; el aviso genérico «Hay datos anteriores conservados» puede ser falso. | Añadir una zona/aviso de proposals con `error` y `scope`, o pintar `proposal.error` en el tablero; contar tareas/sprints como desconocidos cuando la propuesta o el componente falla; prueba de regresión con `partial/proposal.json`. |
| **H-02** | **El arranque termina ante un fallo del primer ciclo, contra A3.** `cli.py:23-24` hace `if not cycle.run_once(): … return code`: si el primer `snapshot` falla, no se levanta el servidor. `cycle.py:23-48` no distingue «producto no identificado» (A2, donde salir es correcto) de «producto identificado pero falla el harness o una lectura global» (A3, donde debe seguir y reintentar). | Un fallo permanente del harness en el arranque obliga a relanzar el visor; no hay servicio, informe en página ni backoff, que es justo lo que A3 exige tras identificar el producto. | Tras el descubrimiento, arrancar siempre el servidor; publicar el diagnóstico y dejar que `Cycle` aplique backoff. Salir con código solo cuando el error sea de descubrimiento/alcance (A2). Probar el caso de fallo permanente en el primer ciclo. |

### Medios

| ID | Hallazgo y evidencia | Impacto | Arreglo sugerido |
|---|---|---|---|
| **M-01** | **`phases.ready` no se emite y `current` se deduce de `pending`.** `snapshot_derived.py:49` construye `phases` con `total`, `completed`, `pending`, `blocked_by` y `current`, sin `ready`; `current` es `pending[0]` si solo hay una pendiente. El esquema ni siquiera exige `ready` (`contract/schema.json:420-426`), aunque el plan dice emitirlo y usarlo para `current` (`docs/plan-dsdd-visual.md:162`, A16 `:733`). `blocked_by` solo incorpora hallazgos de fase (`snapshot_derived.py:74`), no impedimentos de artefactos. | A16 no se cumple: no se puede mostrar la lista de fases listas y una fase pendiente bloqueada por artefactos puede aparecer como «fase actual». `blocked_by: {}` puede significar «sin bloqueos» sin haber comprobado todo. | Calcular `ready` con la regla real de `implement` (`tasks.py:768-791`) y `current = ready[0]` solo si `len(ready)==1`; emitir `ready` y `blocked_by` completos; añadir al esquema y prueba. |
| **M-02** | **`blockers[].kind: unclassified` es imposible en producción.** `snapshot_derived.py:87-90` solo emite `dependency` y `finding`; el esquema lo fija a esos dos valores (`contract/schema.json:368-372`), pese a que el plan exige `dependency|finding|unclassified` (`docs/plan-dsdd-visual.md:165`) y A10 exige la marca «sin clasificar». La UI soporta `blocker-unclassified` (`model.js:99`, CSS `app.css:78`), pero solo se ejercita con datos sintéticos (`tests/js/model.test.js:28-36`). | Un bloqueo que no encaja en la regla de dependencia ni en un hallazgo no se puede representar: o se fuerza una clasificación falsa o se pierde. La rama visual queda muerta en producción. | Emitir `unclassified` cuando no se reconozca la causa, ampliar el enum del esquema y añadir prueba de productor y de DOM. |
| **M-04** | **El modo normal no fuerza `uv --offline`.** `runner.py:21` ejecuta `uv run --script …` sin `--offline` ni `UV_OFFLINE=1`; el entorno solo añade `PYTHONDONTWRITEBYTECODE` (`runner.py:25`). A26 exige «ninguna IA ni red en funcionamiento normal» (`docs/plan-dsdd-visual.md:751`). La medición y la evidencia de instalación usan un `uv` offline preparado externamente, no el comando normal. | Con caché fría o resolución de dependencias, el comando puede acceder a red; el requisito de operación offline no está garantizado y el comportamiento no es determinista en entornos sin red. | Pasar `--offline` (o `UV_OFFLINE=1`) y convertir el fallo de caché en un diagnóstico claro; probar arranque frío sin red. |
| **M-05** | **La validación de contrato en el visor es demasiado laxa para el front.** `contract.py:33` solo exige que `blockers`, `operations` y `phase_findings` sean listas o `null`, sin validar elementos. `model.js:92` hace `blockers.filter(x=>x.kind==…)`: un `blockers:[null]` aceptado por `validate` hace caer `cardOf` con `TypeError` (reproducido con Node). Los tests clasifican expresamente estos ejemplos como «solo productor» (`tests/test_invalid_examples.py:7-8`). | Una regresión del productor puede romper el tablero entero en vez de rechazar la instantánea y conservar la anterior. No es un requisito literal de F4-A3, pero contradice la robustez esperada del consumidor. | Validar formas de `blockers`, `findings`, `sprints`, `operations` y `opening` antes de fusionar (o reutilizar el subconjunto del esquema); añadir prueba roja con `blockers:[null]`. |
| **M-06** | **No hay límite de tamaño de respuesta.** `server.py:15-19` escribe `len(body)` sin tope; `/api/snapshot` y los estáticos se sirven completos. F4-A5 exige «límites de tiempo y de tamaño del subproceso y de la respuesta; cada punto con una prueba» (`docs/plan-dsdd-visual.md:576`). El límite del subproceso sí existe y está probado (`runner.py:19,50`, `tests/test_runner.py:12-14`), pero no el de la respuesta. | Una instantánea o un informe anormalmente grande puede consumir memoria o bloquear el hilo; falta un punto de aceptación exigido. | Limitar el cuerpo de `/api/snapshot` y del informe, devolver un error controlado si se supera y probarlo en `tests/test_server*.py`. |
| **M-07** | **`sync_contract.py --check` no valida el pin declarado.** `scripts/sync_contract.py:6-7` fija por defecto `DSDD=/Users/igoribanez/orca/workspaces/DSDD/visual-snapshot` y `PIN=d598d18…`; `compat/dsdd.json` declara `e8cb909…`. La comprobación compara el `meta.sha` generado con el pin por defecto (`scripts/sync_contract.py:19-22`): ejecutada ahora, termina con `mismatch: compat/dsdd.json` y código 1. La evidencia `docs/fases/F6/evidencia/entorno/contrato.txt` dice «35 pinned files match d598…», no el pin actual. | El contrato y el pin no se pueden verificar con el comando previsto; A21/F6-A1 no quedan cubiertos y un cambio de esquema podría pasar desapercibido. El `schema` en sí coincide (mismo SHA-256 `0517fc…` que `reference/snapshot-schema.json`), pero el proceso está roto. | Leer `sha`/ruta de `compat/dsdd.json` o de argumentos obligatorios, actualizar el `PIN`, y añadir una prueba que ejecute `--check` contra el pin declarado. |
| **M-08** | **F6-H-01 confirmado (declarado): contadores en cero con tareas desconocidas.** `model.js:123-124` calcula las columnas desde `cards`; si `components.tasks.status=error` y `tasks=[]`, el resumen dice «Tareas desconocidas» pero las siete cabeceras muestran `0` (`evidencia/no-escritura/contadores-desconocidos.json`; reproducido). | Se presenta como cero lo que es desconocido; incumple A20 y el principio de `null`≠vacío. | Si `tasksUnknown`, pintar `?` o «desconocido» en las cabeceras y no contar; prueba que asevere las cabeceras, no solo el resumen. |
| **M-09** | **F6-H-03 confirmado (declarado): un id de `phase_findings` que no existe desaparece.** `model.js:78-83` solo pinta el hallazgo si lo encuentra en `view.findings` y cumple acreditación; la zona global filtra por `represented` (`model.js:131`). Reproducido con `phase_findings:['F-missing']`: ni aviso en la tarjeta ni elemento global. | Un hallazgo de fase con referencia rota queda invisible, contra T207 («no encontrado → solo zona global»). | Cuando no se encuentre el id, añadir a la zona global un elemento con la referencia literal; prueba de regresión. |

### Bajos

| ID | Hallazgo y evidencia | Impacto | Arreglo sugerido |
|---|---|---|---|
| **B-01** | **F6-H-04 confirmado (declarado): el banner de conexión no es región viva.** `index.html:26` es un `<p id="connection">` sin `aria-live`/`role`; `status.js:29` lo rellena tras el segundo fallo. `#live-status` (`index.html:25`) solo anuncia el estado global. | La pérdida de conexión no se anuncia a tecnologías de apoyo. | `role="alert"` o `aria-live="assertive"` en `#connection`, o publicar el fallo por `#live-status`. |
| **B-02** | **Deriva de evidencia respecto al pin.** El informe declara que DSDD probado es `d598d18` (`informe-aceptacion.md:3`) y G2 con 44 pruebas (`:8`), mientras `compat/dsdd.json` fija `e8cb909`; la suite `test_snapshot*.py` actual tiene 46 pruebas (ejecutada aquí en verde). La medición A/B también registra `d598d18`. | La trazabilidad F6-A1/A17 no cubre el pin final; no es un fallo funcional (los cambios entre ambos son acotados), pero la evidencia no se corresponde con lo declarado. | Reejecutar G2/G3/medición en `e8cb909` o anotar explícitamente que la evidencia es del pin anterior y que el pin final se validó aparte. |
| **B-03** | **Documentación de estado desactualizada.** `docs/fases/estado.md:7` sigue diciendo F2 «En detalle / Pendiente», aunque F2–F6 están implementadas y existe el informe F6. `README.md:13` describe las zonas como «apertura, hallazgos y operaciones» y omite la zona de sprints que sí pinta `model.js:132`. | Un lector no puede saber el estado real ni todas las zonas de la página. | Actualizar `docs/fases/estado.md` y la descripción de zonas del README; enlazar el informe F6. |
| **B-04** | **El campo `resolved` no existe en el contrato ni en la salida.** `snapshot_derived.py:65-66` filtra los hallazgos resueltos y no emite `resolved`; el esquema de `findings` no lo incluye (`contract/schema.json:536-585`), aunque el plan lo exige (`docs/plan-dsdd-visual.md:161`). | La omisión visible es correcta, pero se pierde la procedencia: un consumidor no puede distinguir «resuelto y omitido» de «no existente». | Añadir `resolved: bool` a cada hallazgo (o documentar la omisión como decisión) y actualizar esquema y pruebas. |

## Revisión específica

### (a) Solo lectura real

El visor no contiene escrituras de fichero: `grep` sobre `src/dsdd_visual` no encuentra `write_text`, `write_bytes`, `mkdir`, `unlink` ni `rename`; solo lee configuración (`config.py:19`), escribe en el socket (`server.py:19`) y lanza subprocesos. `snapshot` está registrado como lectura (`DSDD/src/dsdd/cli.py:138-139`) y no crea registro de operación. Las lecturas de Git usan `GIT_OPTIONAL_LOCKS=0` (`git.py:19`, `snapshot_consistency.py:42`), lo que evita que `git status`/`git diff` refresquen y escriban el índice; `runner.py:25` fija `PYTHONDONTWRITEBYTECODE=1`. La huella del harness lee `diff`, `ls-files` y contenido sin escribir (`snapshot.py:34-59`).

Reserva: `uv run --script` puede escribir en la caché de `uv` (fuera del producto, DSDD y estado) y puede usar red; ver M-04. No reejecuté la huella global antes/después de todos los escenarios (no está permitido leer/tocar el estado); la evidencia de F6 dice que fue idéntica en los casos que midió. El código respalda esa afirmación para las rutas revisadas.

### (b) Seguridad del servidor y del front

- **Servidor:** escucha solo en `127.0.0.1` (`server.py:8`); `Host` debe ser exactamente `127.0.0.1:<puerto>` o `localhost:<puerto>`, con un único `Host` (`server.py:20-22`); `Origin`, si existe, debe ser `http://` de esos hosts; sin `Origin`, `Sec-Fetch-Site` debe faltar o ser `same-origin`/`none`; `same-site`/`cross-site` se rechazan. Rutas por lista blanca (`server.py:25-30`), métodos distintos de GET → 405 (`server.py:31-37`), sin CORS, con CSP `default-src 'self'`, `nosniff`, `no-store` y `Referrer-Policy` (`server.py:13-14`). Cubierto por `tests/test_server.py:13-22` y `tests/test_server_static.py:13-20`.
- **Front:** no hay `innerHTML`/`outerHTML`/`insertAdjacentHTML` ni manejadores inline (`tests/test_static_safety.py:6`); se usa `textContent` (`render.js:7`). `safeText` elimina controles y caracteres bidi (`model.js:10-14`), trunca con límites y `full` marca el recorte. La evidencia hostil de F6 es consistente. No encontré XSS.
- **Huecos:** falta el límite de tamaño de respuesta (M-06); `HEAD` devuelve 405, documentado y probado, no es un defecto. No hay `frame-ancestors`, pero tampoco se exige.

### (c) Manejo de lo desconocido (`null` ≠ vacío)

La fusión distingue bien `null` de `[]`: `merge.py:58` conserva tareas anteriores si `tasks` es `null`; `merge.py:65-80` conserva hallazgos/operaciones/opening y marca `stale`; `merge.py:22-28` deriva `blockers_known`, `action_known`, `phases_known`, `operations_known`; `model.js:102-105` muestra «Bloqueos/Operaciones/Fases desconocidas». Las pruebas lo cubren (`tests/test_contract_merge.py:20-28,44-48`). Los huecos son H-01 (propuesta ilegible como cero), M-08 (cabeceras en cero), M-01 (`ready` siempre desconocido y `blocked_by` aproximado) y el tratamiento de `proposals[].sprints` ausente/null como `[]` en `model.js:132,140` (dentro de H-01).

### (d) F6-H-01…04 y hallazgos nuevos

- **F6-H-01:** confirmado y bien declarado; severidad media (M-08). Es un fallo real de presentación, no una exageración del informe.
- **F6-H-02:** no lo he reproducido. Describe trazas de conexión reiniciada en el servidor de pruebas al cancelar peticiones; no he visto un defecto de producto asociado. Queda como no verificado.
- **F6-H-03:** confirmado y bien declarado; severidad media (M-09).
- **F6-H-04:** confirmado y bien declarado; severidad baja (B-01).
- **Nuevos:** H-01 (propuesta ilegible/cuenta cero), H-02 (arranque abandona), M-01 (`phases.ready`/`current`), M-02 (`unclassified`), B-04 (`resolved`), M-04 (offline), M-05 (validación laxa), M-06 (tamaño de respuesta), M-07 (sync del contrato).

### (e) Coherencia contrato ↔ visor

El esquema `contract/schema.json` es **idéntico** a `DSDD/reference/snapshot-schema.json` en `e8cb909` (SHA-256 `0517fc…`), y `compat/dsdd.json` declara ese mismo `schema_sha256`. Los ejemplos válidos/parciales/inválidos están clasificados y las pruebas los usan (`tests/test_contract_merge.py`, `tests/test_invalid_examples.py`). Ahora bien:

- `scripts/sync_contract.py --check` **falla** con el pin declarado por el `PIN` por defecto antiguo (M-07); la evidencia de F6 es del pin `d598d18`, no de `e8cb909` (B-02).
- El contrato no incluye `ready`, `unclassified` ni `resolved`, y el visor no valida las formas elementales (M-01, M-02, B-04, M-05).
- `compat/dsdd.json` con `auditado: false` y `cierre: null` es honesto.

Las dos correcciones previas son correctas: `snapshot.py:133-135` captura `UnpinnedRead` y aísla la propuesta, y `tests/test_snapshot.py:77-84` lo prueba; `snapshot.py:48-58` trata un repositorio anidado sin seguimiento como `<directory>` y `tests/test_snapshot.py:111-120` comprueba creación y estabilidad. La suite de `snapshot` en `e8cb909` pasa (46/46). Limitación menor: la huella no distingue cambios internos del repositorio anidado, solo su presencia; no afecta al criterio F1-A7 (ficheros versionados), pero conviene saberlo.

### (f) Calidad de las pruebas

Las 38 pruebas del visor y las 22 de Node son reales y aseveran comportamiento, no solo existencia: servidor (Host/Origin/rutas/métodos/cabeceras), fusión, ciclo/backoff/exclusión, runner (timeout, grupo de procesos, salida truncada, stderr), modelo (columnas, fases, edades, avisos, nulos) y seguridad estática. Puntos débiles:

- No hay prueba de la presentación de una propuesta ilegible (H-01), del límite de respuesta (M-06), del modo offline (M-04) ni de `ready`/`unclassified`/`resolved` del productor.
- La equivalencia con `status` se limita a `state`/`commit` en un fixture (`DSDD/tests/test_snapshot_integration.py:76-80`) y no compara `ready_to_test` ni bloqueos/sprints como pide A21.
- T212 comprueba el resumen con tareas desconocidas pero no las cabeceras (`tests/js/model.test.js:70-72`), que es justo F6-H-01.
- No hay prueba roja de F6-H-03 (el informe lo reconoce).
- `test_api_doc.py` solo comprueba que aparecen nombres, no que la documentación sea exacta.

### (g) README y `docs/api.md`

`docs/api.md` describe con precisión rutas, validación de `Host`/`Origin`/`Sec-Fetch-Site`, campos de `status`/`view`, `blockers_known`/`action_known`/`phases_known`/`operations_known`, `ready_known`, `age_s_at_read` y la semántica de `stable`. Especialmente, dice que «el visor no deduce fases listas» (`docs/api.md:7`), lo cual es cierto pero deja constancia del incumplimiento de A16.

`README.md` es correcto en lo esencial: arranque, configuración sin host, solo lectura, `null`≠vacío, pruebas, Node opcional. Le falta mencionar la zona de sprints (`README.md:13`) y `docs/fases/estado.md:7` está obsoleto. No hay afirmaciones de escritura o seguridad que el código contradiga.

## Tabla A1–A27: veredicto del informe frente al mío

Leyenda: **C** = cumple, **P** = parcial, **NC** = no cumple, **NV** = no verificado, **PU** = pendiente del usuario; una celda con dos siglas (p. ej. `NC/P`) indica que el criterio falla en lo esencial pero tiene partes conformes. «Ajuste» indica si el estado del informe es honesto: *ajustado*, *inflado* (demasiado favorable) o *desinflado* (demasiado severo).

| ID | Criterio (resumen) | Informe F6 | Mi veredicto | Ajuste | Comentario / evidencia |
|---|---|---|---|---|---|
| A1 | Arranque sin argumentos desde producto detectable | C (fixture) | C (fixture) | Ajustado | `cli.py:8-25`; DSDD descubre con `workspace.discover` (`workspace.py:151-194`); evidencia `sin-argumentos-normal.json`. No probado con producto real. |
| A2 | Cero/varios candidatos → código ≠0 e informe | C (sondas) | C (sondas) | Ajustado | E13/E14; `report.py:13-24`; `workspace.py:190-193`. |
| A3 | Fallo tras identificar producto no termina el servicio | NV | **NC** | **Inflado** | `cli.py:23-24` sale ante cualquier fallo del primer ciclo; no distingue A2 de A3. H-02. |
| A4 | Informe inicial con elementos §7.3 y prueba sin contexto | C (condiciones) | C (condiciones) | Ajustado | `report.py:13-24`; F6-A4 n=3, un modelo, juez no independiente; el informe lo declara. |
| A5 | Solo lectura y único método GET | NV | P (código favorable) | Ajustado | `server.py:20-37` y pruebas; lecturas Git con `GIT_OPTIONAL_LOCKS=0` (`git.py:19`, `snapshot_consistency.py:42`); no reejecuté la huella global. |
| A6 | Siete columnas + «Otros» con aviso | C (sondas) | C | Ajustado | `model.js:4-8,37-40,123-124`; prueba T200 y navegador. |
| A7 | Agrupación repo → proposal e identidad | NV | P | Ajustado | `model.js:122-125`; `snapshot.py:159-162`; faltan combinaciones. |
| A8 | Tasks activas/integradas/canceladas; entregadas desaparecen | NV | C (código) | Ajustado | `snapshot.py:96-97,110-111`; E2E parcial; no se probó el caso completo de entrega. |
| A9 | Tarjeta con ID, título, etapa, avisos y orden estable | NV | P | Ajustado | `model.js:74-116`, `render.js:53-56`; orden por prioridad y documento (`snapshot.py:157`); faltan reinicios/formatos. |
| A10 | Marcas distintas; `actor` no como esperador | NV | **NC** | **Inflado** | UI soporta `unclassified` (`model.js:99`, CSS), pero el productor no lo emite y el esquema lo prohíbe (M-02); `actor` no se usa. |
| A11 | Hallazgo de fase solo si task/fase acreditadas | NV | P | Ajustado | `snapshot_derived.py:68-78`, `model.js:78-83`; F6-H-03 para id ausente. |
| A12 | Aperturas no congeladas/entregadas; fallo con antigüedad | NV | P | Ajustado | `snapshot_derived.py:151-166`; `merge.py:71-74`; zona `model.js:130`; falta recorrido completo. |
| A13 | Operaciones con tipo/edad/motivo; asociación acreditada; deliver genérico | NV | P | Ajustado | `snapshot_derived.py:105-148`; `model.js:85-100,129`; faltan todos los tipos en DOM. |
| A14 | Toda espera con edad, sin obsolescencia por tiempo | C (sondas) | C (sondas) | Ajustado | `model.js:20-36,88-89`, CSS sin opacidad; evidencia E23; solo `question` y dos edades. |
| A15 | Sprints: etiqueta, integradas/total, listo, implícito, cancelada | NV | P | Ajustado | `snapshot.py:188-196`, `model.js:132,140-142`; propuesta en error sin sprints se cuenta 0 (H-01). |
| A16 | Fases: n/m, `ready` lista, `current` solo con una lista | NC (íntegro) | **NC** | Ajustado | `snapshot_derived.py:49` no emite `ready`; `current` sale de `pending`; esquema sin `ready` (M-01). |
| A17 | Medición de ciclo p95 ≤ 10 s | NV | C (numérico) | **Desinflado** | `combinada.json`: 60 ciclos, p95 1,912 s, 0 fallos; el informe es más severo por separación/carga. Medición en `d598d18`, no en `e8cb909` (B-02). |
| A18 | Intervalo configurable, sin solape, ciclo lento visible | NV | P | Ajustado | `config.py:25-27`; `cycle.py:17-26,56-60`; `tests/test_cycle.py:11-14,23-26`; faltan combinaciones lentas. |
| A19 | Barra con última lectura, edad viva e indicador | NV | P | Ajustado | `model.js:61-72`, `status.js:3,41`, `render.js:31-32`; F6-H-04 para el anuncio de conexión. |
| A20 | Fallo findings/tasks/parcial/alcance/stable | NC (íntegro) | **NC** | Ajustado | `merge.py:58-80`, `model.js:102-105`; además H-01 y M-08. |
| A21 | Contrato y equivalencia con `status`, fallo localizado | NV | **NC/P** | **Inflado** | `tests/test_snapshot_integration.py:76-80` compara solo state/commit; `sync_contract.py --check` falla (M-07); esquema idéntico, pero proceso roto. |
| A22 | `schema.version` + `harness.commit`; rechazo de versión | C (suite) | C | Ajustado | `contract.py:10-11`, `cycle.py:30-44`; `tests/test_cycle.py:18-22`; `snapshot.py:66-72`. |
| A23 | Sin innerHTML; CSP; nosniff; `<script>` como texto | C (sondas) | C | Ajustado | `render.js:7`, `tests/test_static_safety.py:6`, `server.py:14`; evidencia hostil. |
| A24 | Geometría 600/900/1400 + panel real/trackpad | PU | PU | Ajustado | Evidencia automatizada de F6; manual no ejecutado. |
| A25 | Instalación limpia y `--offline` tras warm-up | NV | P | Ajustado | `cold-offline.txt` falla por `setuptools`; `warm.txt` pasa; instalación fría con red no ejecutada. |
| A26 | Ninguna IA ni red en funcionamiento normal | NV | **NC** | **Inflado** | `runner.py:21` no fuerza offline (M-04); no hay IA. |
| A27 | Capacidades no entregadas en §14 | NC (íntegro) | **NC** | Ajustado | `docs/plan-dsdd-visual.md:690-704` no se actualizó; el informe lo dice. |

## Tabla F6-A1…A8

| ID | Informe | Mi veredicto | Comentario |
|---|---|---|---|
| F6-A1 | NV (íntegro) | NV (parcial) | G1/G3 no reejecutadas; G2/medición en `d598`, pin actual `e8cb909`. Yo ejecuté 46/46 `snapshot` y 38/38 visor en `e8cb909`. |
| F6-A2 | NV (íntegro) | P | Medición válida (60 ciclos, p95 1,912 s), pero en `d598` y sesiones consecutivas; el informe declara las diferencias. |
| F6-A3 | NV | NV | `cold-offline` falla; `warm` pasa; red real no probada. |
| F6-A4 | C (condiciones) | C (condiciones) | n=3, un modelo, juez no independiente; el informe lo declara. |
| F6-A5 | C | C | Tabla A1–A27 y matriz v2 existen; huecos explícitos. |
| F6-A6 | NV | NV | No hice verificación mecánica de todos los enlaces. |
| F6-A7 | NV (íntegro) | NV | Comparaciones de contenido/entorno no reejecutadas. |
| F6-A8 | NV | NV | `grep` no halla atribución a IA en el visor, pero no es una revisión exhaustiva de todos los artefactos. |

## Lo que no pude verificar

- La suite completa G1 de DSDD (no permitida; ~12 min) y las G1/G3 de la evidencia F6. Solo ejecuté `test_snapshot*.py` (46/46) y la suite del visor (38/38).
- Navegador real, panel de Orca, trackpad, anchuras 600/900/1400 y revisión visual (A24, F5-A1/A3/A7): no ejecutado.
- Producto DSDD real: toda la evidencia es de fixtures sintéticos.
- Instalación fría con red real y comportamiento de `uv` con caché vacía (A25/F6-A3); solo leí `cold-offline.txt`/`warm.txt`.
- Huella antes/después de `~/.local/state/dsdd`, caché de hooks y checkout completo en todos los escenarios: no leí/tocó el estado real; solo revisé el código y la evidencia declarada.
- Verificación mecánica de todos los enlaces de F6 (F6-A6) y revisión de todos los artefactos para F6-A8.
- Reproducción de F6-H-02 (trazas de conexión reiniciada) y de los escenarios E parciales de la matriz v2.
- Medición de rendimiento propia; acepté los datos crudos de A/B y comprobé el cálculo nearest-rank (`tests/test_measure_cycle.py`).

## Conclusión

El visor es un consumidor de solo lectura, razonablemente defendido en seguridad y con una suite de pruebas útil; el productor `snapshot` es rápido, aísla errores por propuesta y las dos correcciones previas están bien hechas. Pero la entrega **no está lista para un cierre OK**: una propuesta ilegible se muestra como cero (H-01), el arranque abandona en el primer fallo (H-02), `phases.ready`/`unclassified`/`resolved` no existen en la práctica (M-01/M-02/B-04), el modo normal no garantiza offline (M-04), el contrato no se puede verificar con el pin declarado (M-07) y A3/A10/A16/A20/A21/A26/A27 no se cumplen. El informe de aceptación es inusualmente honesto al declarar muchos de estos límites, pero ser honesto sobre un hueco no lo convierte en cumplido: la calificación correcta es **OK con reservas**, no OK técnico.
