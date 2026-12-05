# F6 / G3 · Cobertura T200–T219 en `tests/js/model.test.js`

Fecha: 2026-12-05. Ámbito: solo capa de modelo (`src/dsdd_visual/static/model.js`), sin tocar `src/`.

## Ejecución

Comando del encargo:

```
cd /Users/igoribanez/Documents/Personal/DSDD-Visual && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -I -m unittest tests.test_model_js -v
```

No es ejecutable en este árbol: `-I` ignora `PYTHONPATH` y anula el directorio actual en `sys.path`, y `tests/` no es un paquete (no hay `tests/__init__.py`), por lo que falla antes de lanzar Node con `ModuleNotFoundError: No module named 'tests'`. El intento literal queda en `comando-brief.txt` / `comando-brief.exit` (exit 1). No se ha creado `tests/__init__.py` porque el encargo solo permite tocar `tests/js/model.test.js` y `tests/support/view_cases.py`.

Equivalente usado (mismo test, invocación documentada en `AGENTS.md`, descubriendo solo `test_model_js.py`):

```
cd /Users/igoribanez/Documents/Personal/DSDD-Visual && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_model_js.py' -v
```

Tres ejecuciones: `run-1.txt`/`run-1.exit`, `run-2.txt`/`run-2.exit`, `run-3.txt`/`run-3.exit` (0, 0, 0). Como `tests/test_model_js.py` solo imprime la salida de Node cuando falla, se añade `node-directo.txt`/`node-directo.exit`: ejecución directa de `node --test tests/js/model.test.js` con el `cases.json` real generado por `view_cases.cases()`. Resultado: **22 tests, 22 pasan, 0 fallan, 0 saltados, 0 todo**.

## Tabla de cobertura

| ID | Test(s) | Estado | Qué falta |
|---|---|---|---|
| T200 | `T200: siete columnas, planning con draft y estado crudo; lanes por manifiesto y repo ausente al final` | cubierto | — (7 columnas; `draft`→`planning` con `card.state` crudo; orden `server`,`client`, luego repo ausente al final + banner) |
| T201 | `T201: estado null o fuera de enum va a Otros, columna solo si hay alguno y sin sobrescribir` | cubierto | — (columna «Otros» solo con ≥1; `null` y estado desconocido; no muta el estado de entrada) |
| T202 | `T202: dependencia con estado vivo y sin estado inventado si falta` | cubierto | — |
| T203 | `T203: bloqueo finding con ref y kind desconocido o ausente como Sin clasificar` | cubierto | — (`ref` = id; `kind` desconocido y ausente) |
| T204 | `T204: blockers incompletos o null dan Bloqueos desconocidos y listan los parciales` | cubierto | — (`blockers: null`; `blockers_incomplete`; los bloqueos parciales siguen listados) |
| T205 | `T205: pregunta viva y rótulos de role/blocked/interrupted/running; no asociada solo en zona` | cubierto | — (edad viva 5 s + 60 s = 65 s; los cuatro rótulos; operación no vinculada solo en la zona) |
| T206 | `T206: operaciones de 5 s y 5 h, misma clase y orden, sin obsolescencia; running con nota D9` | cubierto | — (mismo `type`, orden recibido 65 s / 18060 s, `stale=false`; nota D9 en la zona) |
| T207 | `T207: hallazgo de fase acreditado en tarjeta y no acreditado en zona global`; `T207: task integrada o cancelada deja el hallazgo de fase solo en la zona global` | **parcial** | **Hallazgo (no se añadió test rojo):** si un id de `task.phase_findings` no existe en `view.findings`, `model.js` no lo pinta en la tarjeta **ni** lo deja en la zona global con referencia literal; desaparece. El plan pide «no encontrado → solo zona global con referencia literal». `integrated`/`cancelled` sí funcionan. |
| T208 | `T208: short recorta a 140 y primera línea; full acota a 4000 con recortado` | cubierto | — |
| T209 | `T209: safeText limpia controles, bidi y ceros, y admite null, número y objeto` | cubierto | — (C0 y C1, U+202E/U+2066, zero-width, 1 MB → ≤4000 con «…», `null`/número/objeto) |
| T210 | `T210: sprints implícitos, integrated/ready nulos y note literal sin tocar otras proposals` | cubierto | — |
| T211 | `T211: fases ausentes, desconocidas y sin ready; current solo si viene` | cubierto | — (`ready: null` sin «Fases listas»; `current` solo si viene; `blocked_by` desconocido; `n/m`; `plan_status` `none`/`error`) |
| T212 | `T212: contadores solo con conocidos y desconocidos aparte` | cubierto | — (`bloqueos desconocidos: 2 · estado desconocido: 1` con conocidos; tareas/operaciones/sprints en error se anuncian aparte; no aparece `bloqueos desconocidos: 0` cuando no se sabe) |
| T213 | `T213: componente en error avisa con last_ok_at y no finge zona conocida` | cubierto | — (`drafts`, `findings` y `operations` en error: `error=true`, `items` vacío y `last_ok_at` conservado). El texto literal «ninguna/sin» no vive en `model.js`; se comprueba el dato que lo sustituye. |
| T214 | `T214: stale y stage_stale usan su read_at sin mezclarse con la edad de operaciones` | cubierto | — (`stale` y `stage_stale` con su sello y edad; la edad de la operación se mantiene independiente). La etiqueta visual «dato anterior» pertenece a la capa de pintado, no al modelo. |
| T215 | `T215: describeStatus cubre etiquetas, lectura, avisos y backoff` | cubierto | — (`ok/partial/failed/starting`; `last_complete_at` `null` y con valor; `possibly_inconsistent`; `notices`; `backoff_s` 0 vs 30) |
| T216 | `T216: cycleError distingue códigos, duración/exit y backoff 0 frente a >0` | cubierto | — (los 11 códigos de §4.6, código desconocido literal, `visor-timeout` con duración y exit, distinto de `cycle-timeout`, backoff 0 vs >0) |
| T217 | `T217: formatAge con límites y valores inválidos` | cubierto | — (0, 59, 60, 3599, 3600, 90061; negativos y `NaN`) |
| T218 | `T218: view null es explícita` | cubierto | — |
| T219 | `T219: mismo id en proposals distintas no se mezcla ni resuelve mal la dependencia` | cubierto | — (mismo `T01` en `alpha`/`beta` y en `server`/`client`: lanes separadas y dependencia resuelta por proposal+repo+id) |

## Test de integridad de IDs

`T2xx-ids: todos los IDs cubiertos aparecen en algún título declarado` mantiene la lista `IDS` con T200–T219 y falla si algún ID no aparece como prefijo (`T2xx:`) de un test registrado. Los 20 IDs tienen al menos un test.

## Hallazgos

1. **T207 incompleto (modelo):** `phase_findings` con un id que no está en `view.findings` se pierde: ni aviso en tarjeta ni entrada en la zona global. Contradice la expectativa «no encontrado → solo zona global con referencia literal» de `docs/fases/F5/plan.md`. No se añadió un test rojo; queda aquí para decidir si se corrige `model.js` en otra tarea.
2. **Comando del encargo no ejecutable** por la combinación `-I` + ausencia de `tests/__init__.py` (detalle arriba). No se modificó estructura de tests.
