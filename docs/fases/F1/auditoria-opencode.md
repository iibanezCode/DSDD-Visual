# F1 · Auditoría independiente (OpenCode)

**Fecha:** 2026-12-05
**Fase:** F1 — `snapshot` experimental de solo lectura
**Implementador:** Codex
**Auditor:** OpenCode (DevExpert Chat), sesión separada
**Base auditada:** DSDD `8b2a58b5ae3cf92352866833d7c455b54770070e`
**SHA final auditado:** `4bce55166cc33ab17bde01a1472682f35eaacb7b` (rama `visual-snapshot`)
**Árbol del SHA final:** limpio, `git status --porcelain` vacío
**Ancla de validación:** `docs/fases/F1/evidencia/manifiesto-sha256.txt`, 93 entradas, SHA-256 del propio manifiesto `3aa1746c09e3d7ea75e183f2840fcb6935a04d4fc1922cf6df96f68778b1c8c3`
**Manifiesto anterior:** `docs/fases/F0/evidencia/manifiesto-sha256.txt`, 226 entradas, SHA-256 `3df362a617b1050dfb891e115b45770c95f77f18bdbb7d44654ef0831caf9025` (el mismo que dejó escrito el cierre de F0 antes de empezar F1)
**Scratch de auditoría:** `/private/tmp/dsdd-visual-f1-val/` (checkout propio del SHA final, fixtures, inyecciones y capturas)

> Este informe cubre el papel que el plan §10 denomina `informe-validacion.md`. Se entrega como `auditoria-opencode.md`, nombre usado por el coordinador y por F0.

---

## 1. Veredicto

**OK técnico de F1** para el SHA `4bce55166cc33ab17bde01a1472682f35eaacb7b`, con árbol limpio y sin hallazgos críticos ni altos abiertos. Se cumplen los doce criterios F1-A1…F1-A12 con evidencia reproducible; la puerta §12(e) se satisface. Pasan a F2 **un hallazgo medio y cuatro bajos**, ninguno de los cuales invalida el contrato para los casos que F1 declara.

Las dos salvedades que el implementador declaró como «no cumple literalmente» / «no verificado íntegramente» se resuelven así:

- **F1-A4 (operaciones truncadas):** **cumple** con la interpretación que el propio plan exige. F1 no debe leer registros de operación; que `status` falle con exit 2 y `snapshot` devuelva `operations: not-implemented` con exit 0 no es una divergencia de datos, sino el caso S4 previsto. Se deja constancia de la tensión literal en F1-V1-05.
- **F1-A8 / F1-A12:** **cumplen con evidencia equivalente**. La huella de contenido de los ficheros sin seguimiento de DSDD no se tomó en S0, pero sus `mtime` son anteriores al primer commit de F1 y sus hashes no cambiaron durante la auditoría; el manifiesto de F0 coincide con el hash que su cierre registró antes de F1. Ver F1-V1-04.

Siguen **PENDIENTE-USUARIO**, fuera del OK técnico y bloqueantes solo para F5: protocolo manual de S1, caso real de S4 e integración de la rama en el `main` de DSDD. F1 no los da por resueltos.

---

## 2. Método

1. Lectura del plan, del esquema y del código **antes** de contrastar el informe del implementador; revisión posterior de `informe-implementacion.md`, `hallazgos-para-F2.md` y del manifiesto.
2. Verificación del SHA, rama, árbol limpio y manifiestos al empezar y al terminar.
3. Checkout propio y limpio del SHA final en `/private/tmp/dsdd-visual-f1-val/checkout`; `import dsdd` resuelve a `…/checkout/src/dsdd/__init__.py`. No se usó la worktree de Codex para las pruebas.
4. Reejecución propia, sin tocar DSDD, DSDD-2, el estado real ni la evidencia del implementador:
   - G1 completa y aislada; G2; comparación de conjuntos de IDs contra la base.
   - Fixtures reconstruidos con el generador congelado de F0 desde el checkout base `8b2a58b`: `small`, `barrier`, `custom` (16 tasks), `closed`, `cancelled`, `e19` (40 tasks) y `delivery`.
   - Contrato/desconocidos/orden/esquema sobre cada fixture; equivalencia con `status`; no escritura ×20; harness; no regresión de `status`/`validate`; inyecciones de fallo y formas inválidas.
5. Huellas propias del entorno antes/después (DSDD principal, DSDD-2, ramas, worktrees, estado real, caché, recursos de suite, visor).

Entorno: macOS 27.0.1, Python 3.15.2, PyYAML 6.0.3. Todas las ejecuciones con `PYTHONDONTWRITEBYTECODE=1`, `DSDD_STATE_DIR`, `DSDD_HOOK_STATE`, `TMPDIR` y `--state-dir` aislados en el scratch. El plan R3 exige expresamente ejecutar `snapshot` con `PYTHONDONTWRITEBYTECODE=1`.

---

## 3. Ancla, alcance del diff y preservación

- **Diff:** 23 ficheros, `+3043 / -1`, todos dentro de la lista permitida de §12: `src/dsdd/snapshot.py`, `src/dsdd/cli.py`, `reference/snapshot-schema.json`, `reference/snapshot-examples/**`, `docs/snapshot.md`, `docs/workflow.md`, `tests/test_snapshot*.py` y `tests/snapshot_schema_support.py`. Cero ficheros fuera de la lista.
- **`cli.py`:** solo 17 líneas añadidas y **una** eliminada; la eliminación es exactamente la línea de inclusión de `snapshot` en `_read_only`. El registro y el despacho son adiciones.
- **Pruebas previas:** ninguna modificada ni saltada; los 158 IDs de la base siguen presentes (ver A1).
- **Commits:** cinco, todos de Igor Ibañez, sin tráiler ni nota de atribución a IA. `HEAD` es el SHA final y `8b2a58b` es ancestro.
- **Manifiestos:** F1 93/93 `OK` y F0 226/226 `OK` verificados antes de escribir este informe. El hash del manifiesto F0 coincide con el que su cierre registró antes de F1, de modo que la evidencia de F0 no cambió durante F1. Este informe queda fuera del manifiesto F1 y no altera sus entradas.
- **DSDD principal:** `HEAD`, `git status`, ramas, worktrees y hash de los ficheros sin seguimiento **idénticos** antes/después. La única alta en el `.git` es la rama `visual-snapshot` con su worktree en `~/orca/workspaces/DSDD/visual-snapshot`, apuntando al SHA final.
- **DSDD-2:** estado y los tres ficheros de trabajo (`docs/workflow.md`, `reference/roles.md`, `docs/skills-roles-model.md`) idénticos. No se tocó la worktree ni el posible conflicto de `docs/workflow.md`.
- **Estado real y caché:** `~/.local/state/dsdd` (12 ficheros) y `~/.cache/dsdd` (1 fichero) con la misma huella `hash+tamaño+mtime`. No se escribió estado real.
- **Productos reales:** no se ejecutó ninguna orden contra un producto real.
- **Efecto externo:** `/tmp/dsdd-suite-resources-<uid>` creció de 825 a 857 entradas por las reejecuciones de la auditoría. Es el único delta de entorno y es el efecto esperado de las pruebas; no se limpió nada ajeno.

---

## 4. Criterios

| ID | Resultado | Comprobación propia | Evidencia |
|---|---|---|---|
| **F1-A1** | **Cumple** | G1 ejecutada sola en el checkout propio: `Ran 175 tests in 466.230s`, `OK`, exit 0, 0 fallos/errores/saltos. `import dsdd` desde `…/checkout/src`. Conjuntos de IDs independientes del runner: base 158, final 175, **0 IDs perdidos y exactamente 17 nuevos** (los tres ficheros `test_snapshot*`). El informe declara 446,123 s; la diferencia es solo de tiempo de máquina, mismos 175 IDs y mismo `OK`. | `logs/g1.txt`, `logs/testids-base.txt`, `logs/testids-final.txt`, `logs/import-check.txt` |
| **F1-A2** | **Cumple** | 20 lecturas sobre `small`: 20 exits 0, 95 ficheros antes/después, `operations/` 3→3, `locks/` 7→7, `changed: []`; sin `__pycache__` en el checkout ni en la worktree. El producto, sus repos y su estado no cambiaron. | `logs/no-write-small.json` |
| **F1-A3** | **Cumple** | Los 3 válidos y 3 parciales del contrato se aceptan; los 8 inválidos se rechazan con el motivo esperado (`required`, `type`, `const`, `enum`, `duplicate key`). Seis mutaciones propias adicionales se rechazan con el motivo correcto (`blockers` array, clave duplicada, `harness` ausente, `consistency` distinta de `false`, commit corto, error sin `scope`). El snapshot real de `small` valida. | `logs/schema.txt`, `reference/snapshot-schema.json` |
| **F1-A4** | **Cumple** (interpretación; F1-V1-05) | Equivalencia con `status` en **siete** fixtures: `small` (4 tasks), `barrier` (4), `custom` (16), `closed` (4), `cancelled` (4), `delivery` (1) y `e19` (40). En todos: `status` 0, `snapshot` 0, **0 diferencias** por clave en `state`, `commit`, `priority`, `depends_on`, sprint y `ready_to_test`. Donde `status` falla por datos: propuesta con YAML inválido → `status` 2, `snapshot` 0 con error `proposal/alpha` y `beta` intacta; plan de task inválido → `status` 2, `snapshot` 0 con solo esa task en error; release inválido → `status` 2, `snapshot` 0 con `proposals`/`tasks` nulos y `release-unreadable`. La excepción de `operations/*.json` truncado es deliberada y está explicada abajo. | `logs/equiv-{small,barrier,custom2,closed,cancelled,delivery,e19}.json`, `logs/badproposal-*.json`, `logs/taskonly-*.json`, `logs/fault-release*.json`, `logs/truncated-*.json` |
| **F1-A5** | **Cumple** (reserva media F1-V1-02) | Reproducidas por mí: propuesta ilegible → éxito parcial con `proposal/<ref>`, resto intacto; task con `plan.yaml` malformado → solo esa task en error; release ilegible → `proposals`/`tasks` `null` + `release-unreadable`; manifiesto inválido → exit 2 con `{error, exit_code}`; sin producto / varios productos → exit 3; excepción inesperada inyectada (`RuntimeError` en `workspace.discover`) → exit 4 con `internal error:`. Extra: `PermissionError` al leer una propuesta → error de alcance `retryable: true` y `beta` intacta. Las formas de metadatos mal tipadas que escapan al alcance se registran en F1-V1-02. | `logs/fault-proposal.json`, `logs/taskonly-snapshot.json`, `logs/fault-release.json`, `logs/global-invalid.json`, `logs/global-none.json`, `logs/global-multiple.json`, `logs/global-internal.json`, `logs/fault-oserror.json` |
| **F1-A6** | **Cumple** (evidencia F1-V1-03) | Fixture propio con dos propuestas: `zeta` con `opened` 2026-12-04 y `alpha` con 2026-12-05. Salida: `zeta` antes que `alpha`, aunque alfabéticamente iría después. Con prioridades 5, 5, 1 y 0 en el orden del documento: salida 5, 5, 1, 0 conservando el orden documental entre iguales. | `logs/order-snapshot2.json`, `logs/contrato-order.txt` |
| **F1-A7** | **Cumple** | Checkout limpio: `commit` = `git rev-parse HEAD`, `dirty_hash` = hash del árbol vacío (`e3b0…`), `local_changes: false`. Fichero versionado modificado: `dirty_hash` 4bfc… y `local_changes: true`. Fichero nuevo sin seguimiento: `dirty_hash` ba61…; restaurado: vuelve a e3b0…. Fuera de Git: `commit: null`, `dirty_hash: null`, exit 0. `docs/snapshot.md` aclara que el hash no fija ficheros ni refs durante la lectura. | `logs/harness.json` |
| **F1-A8** | **Cumple** con evidencia equivalente (F1-V1-04) | Huellas propias antes/después: único delta `suite_resources` 825→857. Idénticos: `main_head`, `main_status_sha`, `main_worktrees_sha`, `main_branches_sha`, hash de los ficheros sin seguimiento de main, `dsdd2_status_sha`, los tres ficheros de DSDD-2, `state_fp`, `cache_fp`, `f0_manifest_sha`, `f1_manifest_sha`, `worktree_head` y `worktree_status`. Rama y worktree nuevas: solo `visual-snapshot` en el SHA final. Todos los `mtime` de los ficheros sin seguimiento de main son ≤ 2026-12-04T00:34:34 (hora local, UTC+1), anteriores al primer commit de F1 (2026-12-05T05:50:44+01:00). | `logs/env-before.txt`, `logs/env-final.txt`, `evidencia/entorno/comparacion.txt` |
| **F1-A9** | **Cumple** | Diff completo revisado: 23 ficheros, +3043/−1, todos en la lista permitida; `cli.py` con +17/−1 y la única eliminación es la línea de `_read_only`. `status` y `validate` dan salida idéntica a la base en los siete fixtures, incluidos los exit 2 de `validate` en `custom` y `e19`. Ninguna prueba previa modificada ni saltada. | `evidencia/git/diff-stat.txt`, `evidencia/git/cli-diff.txt`, `logs/no-regresion-*.json`, `logs/testids-*.txt` |
| **F1-A10** | **Cumple** | Escaneo propio en ocho fixtures (`small`, `barrier`, `custom`, `closed`, `cancelled`, `e19`, `delivery`, `order`): `blockers`, `action`, `phases`, `findings`, `operations` y `opening` siempre `null`; `blockers_incomplete` y `action_unknown` siempre `true`; los cuatro componentes de F2 siempre `not-implemented` con `errors: []`; ningún `[]` en campos no calculados; sin claves globales prohibidas (`state`, `valid`, `exit_code`, `recommended`). Cero problemas en todos. | `logs/contrato-*.txt`, `evidencia/contrato/escaneo.json` |
| **F1-A11** | **Cumple** | `consistency` es exactamente `{"checked": false}`. `docs/snapshot.md` declara que F1 no garantiza coherencia, enumera las lecturas no fijadas (descubrimiento, `docs.head`, `proposals.frozen`, `tasks.task_status`, planes y cabezas de integración), cita las lecturas mixtas y el JSON truncado de F0 S6, y afirma que ningún valor debe tratarse como vista atómica. Ninguna prueba ni documento promete atomicidad; la «estabilidad» que se menciona es la del hash de un checkout limpio y la del orden, no la de una lectura coherente. | `docs/snapshot.md`, `logs/small-snapshot.json` |
| **F1-A12** | **Cumple** | `docs/snapshot.md` cubre invocación, esquema, reglas, tabla de `retryable`, evolución y límites; `docs/workflow.md` gana exactamente una fila con enlace. Cinco commits sin atribución a IA. `HEAD` = SHA final, árbol limpio, `8b2a58b` ancestro. Manifiestos F1 93/93 y F0 226/226 antes y después; el hash del manifiesto F0 coincide con el registrado en su cierre pre-F1. `informe-implementacion.md` y `hallazgos-para-F2.md` presentes. Esta auditoría independiente cierra el «no verificado íntegramente» que el informe dejaba en A12. | `evidencia/manifiesto-sha256.txt`, `evidencia/git/log.txt`, `docs/snapshot.md`, `docs/workflow.md` |

---

## 5. A4 · Operaciones truncadas: interpretación y veredicto

El plan §3 y §8.2.8 exigen que `snapshot` **no lea** registros de operación y que los marque como desconocidos. Por tanto, el caso de un `operations/*.json` truncado se comporta así:

- `status`: exit 2, `{"error": "Invalid local state at …/operations/ffffffffffffffff.json: Expecting value: line 1 column 7 (char 6)", "exit_code": 2}`.
- `snapshot`: exit 0, `components.operations = {"status": "not-implemented", "errors": []}`, `operations: null`, 4 tasks y 1 propuesta leídos con normalidad.

Esto **no** es una falta de aislamiento: no hay unidad de operación que aislar porque F1 no la lee. La frase genérica de A4 («donde `status` falla, `snapshot` emite un error de alcance») no puede aplicarse a una fuente que F1 tiene prohibido leer. El veredicto es **cumple**, y la tensión de redacción se registra como F1-V1-05 para que el plan o el cierre la aclaren. Para las fuentes que F1 sí lee, la regla se cumple: propuesta, task y release inválidos quedan aislados como se detalla en A4/A5.

---

## 6. A8 · Evidencia equivalente

El implementador declaró que no hasheó el contenido de los ficheros sin seguimiento de DSDD en S0. La comprobación equivalente que sí existe:

- Los dos únicos ficheros/directorios sin seguimiento de main son `docs/data-model-consolidation-plan.md` y `dsdd/`; sus 34 ficheros tienen `mtime` máximo 2026-12-04T00:34:34 (hora local, UTC+1), anterior al primer commit de F1 (2026-12-05T05:50:44+01:00).
- Su hash agregado es idéntico antes y después de toda la auditoría (`7bd79e60…`), igual que el hash de `git status` de main (`ab46fea…`).
- El manifiesto F0 conserva el hash `3df362a6…` que su cierre registró antes de F1 y sus 226 entradas siguen verificando.

No es una garantía imposible de reconstruir: es evidencia suficiente de que F1 no tocó esos ficheros. Se recomienda que F2 empiece a capturar el hash de contenido de los ficheros sin seguimiento de main en sus huellas S0, para no repetir la discusión (F1-V1-04).

---

## 7. Hallazgos

| ID | Severidad | Hallazgo | Evidencia | Recomendación |
|---|---|---|---|---|
| **F1-V1-01** | Baja | La nota de sprint usa `«1 cancelada(s): DSDD no la cuenta como integrada»`; el ejemplo normativo del plan §6.2.5 dice `«1 cancelada: DSDD no la cuenta como integrada»`. El conteo y `ready_to_test: false` son correctos. | `logs/cancelled-snapshot.json`; plan §6.2.5 | Alinear el texto con el ejemplo o documentar la regla de plural en `docs/snapshot.md`. No bloquea. |
| **F1-V1-02** | Media | Ciertas formas mal tipadas pero YAML válido escapan del error de alcance y abortan la instantánea con exit 4: `release.yaml` con `proposals: 5` → `internal error: 'int' object is not iterable`; propuesta con `base: null` → `internal error: unsupported operand type(s) for +: 'NoneType' and 'str'`; propuesta con `contracts: 5` → `internal error: 'int' object has no attribute 'items'`. En los tres casos el resto del producto se pierde, contrario al objetivo de visibilidad parcial. `status` empeora el comportamiento (exit 1 con traza) en `base: null` y `contracts: 5`, lo que confirma que es una validación de forma ausente en el harness, no un fallo exclusivo de F1. A5 permite literalmente exit 4 para excepciones inesperadas, por eso no es alto. | `logs/fault-release-scalar.json`, `logs/fault-base-null.json`, `logs/shape-contracts.json`, `logs/fault-base-null-status.json`, `logs/shape-contracts-status.json` | Validar la forma antes de usarla: `release.proposals` como mapping/lista de cadenas; `proposal.base` como cadena no vacía; `contracts` como mapping de entradas mapping. Convertir el fallo en `Invalid` dentro del `try` con alcance (`release-unreadable` / `proposal-unreadable`, `retryable: false`) y añadir pruebas G2. No ampliar el `catch` a `Exception` sin acotar. |
| **F1-V1-03** | Baja | No existe `docs/fases/F1/evidencia/orden/*.json`, pese a que el plan §10 lo incluye en la estructura de evidencia y A6 lo cita como evidencia esperada. El criterio sí está verificado por la prueba G2 y por mi fixture independiente. | `evidencia/` (no hay `orden/`); `logs/order-snapshot2.json` | Añadir la captura de orden a la evidencia o dejar constancia en el cierre de que G2 + la comprobación del validador sustituyen ese fichero. No afecta a la corrección. |
| **F1-V1-04** | Baja | A8 no tiene hash de contenido de los ficheros sin seguimiento de main en S0. La evidencia equivalente (mtimes anteriores a F1, hashes estables antes/después, manifiesto F0 encadenado a su cierre) es suficiente, pero la limitación debe quedar explícita. | `logs/env-before.txt`, `logs/env-final.txt`, `evidencia/entorno/antes.txt`, `evidencia/entorno/despues.txt` | Documentar la equivalencia en el cierre y adoptar huellas de contenido en F2. No bloquea F1. |
| **F1-V1-05** | Baja | Tensión de redacción en A4: el plan dice «donde `status` falla, `snapshot` emite un error de alcance», pero el propio plan prohíbe a F1 leer operaciones. El comportamiento correcto es el observado (exit 0 con `operations: not-implemented`). | `logs/truncated-status.json`, `logs/truncated-snapshot.json`; plan §3 y §8.2.8 | Aclarar la frase en el plan o en el cierre: la regla se aplica solo a las fuentes que F1 lee. No es un defecto de código. |

---

## 8. Límites de esta auditoría

- No he modificado el código ni he implementado F2; las pruebas e inyecciones viven solo en el scratch.
- No he ejecutado el protocolo manual de S1 ni el caso real de S4; siguen `PENDIENTE-USUARIO`.
- No he probado refs en movimiento, interrupciones, ABA ni concurrencia real: F1 declara `consistency.checked=false` y F3 es quien debe fijar fuentes.
- Las inyecciones de forma inválida (`base: null`, `contracts: 5`, `release.proposals` escalar) son casos propios del auditor, no estaban en G1/G2; se aportan como evidencia nueva para F2.
- El veredicto queda ligado al SHA `4bce55166cc33ab17bde01a1472682f35eaacb7b`. Cualquier cambio posterior de código anula esta validación para ese nuevo SHA.
