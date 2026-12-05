# Spike de rendimiento (4–5 de diciembre de 2026)

Ejecutado contra el commit `8b2a58b` de DSDD (checkout con cambios ajenos sin commitear), en un MacBook con Apple M3 Pro (12 núcleos), `git` local, SSD, caché de SO caliente. Nada de DSDD ni de productos reales se modificó: los fixtures se construyen con el harness real en un directorio aparte (`build_fixture.py`) y las medidas comparan antes/después el contenido de `.git` y del estado (`measure.py`, columna `unchanged`). `status` se ejecuta con el intérprete del venv de DSDD y `PYTHONDONTWRITEBYTECODE=1` (no se midió `uv run --script` en frío).

| Fichero | Contenido |
|---|---|
| `build_fixture.py` | Construye `docs`+`server`+`client`+estado con P proposals de N tasks; en cada proposal `T01` (server) implementada (estado `implemented`, no `implementing`) (la de la primera, integrada), `T03` (server) planificada; hallazgo bloqueante en la primera. |
| `measure.py` | Ejecuta `workflow.py status --json` N veces como proceso, cuenta estados, comprueba que no cambia nada. |
| `profile_status.py` | Perfil en proceso de `queries.status`, con variantes que memoizan (solo en el proceso del spike) y lecturas complementarias. |
| `replay_parallel.py` | Reproduce las llamadas git distintas de un ciclo, en serie y con hilos. |
| `results-2x20-status.json`, `profile-2x20.txt`, `results-2x50-status.json`, `profile-2x50-memo.txt`, `replay-parallel.txt`, `build-2x50.log` | Salidas en bruto. |
| `real-fitos-status-error.json` | `status` sobre el único producto DSDD registrado en esta máquina (FitOS): falla con el manifiesto actual. |

## Resultados

| Escenario | Tasks | `status` actual | + `findings` una vez por proposal | + caché de `git.run` en el ciclo | Solo las llamadas git distintas, 8 hilos |
|---|---:|---:|---:|---:|---:|
| 2 proposals × 20 (objetivo) | 40 | **82,6 s** (mediana de 5: 82,3–83,2) | 7,6 s | 3,9 s | 0,5 s |
| 2 proposals × 50 (mayor escala, no requisito) | 100 | **478,8 s** (1 medida) | 17,9 s | 8,4 s | 1,2 s |

Llamadas a git: 2×20 → 5.355 (250 distintas); 2×50 → 31.293 (550 distintas). Todo el tiempo es creación de procesos `git` (~15 ms cada una): `git_time` = 82,2 s de 82,6 s. Lecturas complementarias de un monitor (2 `propose.yaml`, 4 `plan.yaml`, 13 registros de operación): 0,32 s con 19 llamadas git, sin optimizar.

## Cuello de botella

`proposals.findings` (`proposals.py:357`) se ejecuta 41 veces (39 desde `tasks.blockers`, `tasks.py:66`), una por task, y cada ejecución recorre todas las tasks de la proposal con `git rev-parse`, dos `for-each-ref` y `git show` por task: coste cuadrático. Es ~97 % del tiempo (79,7 s de 83,6 s en el perfil). El resto (`task_status`, `sprint_progress`) es ~3,5 s.

## Límites de esta evidencia

- Fixtures sintéticos construidos por el harness: solo 4 tasks fuera de `pending` por escenario (3–4 en ejecución, como pidió el usuario) y 1 hallazgo; no hay `restarts/`, snapshots de reinicio ni muchos refs de hallazgos, que añadirían llamadas git.
- Una sola máquina, SSD y caché caliente; sin medir arranque en frío ni `uv run --script`.
- Las variantes con memoización y con hilos son experimentos en el proceso del spike: demuestran el margen, no son una implementación ni se han validado semánticamente (equivalencia de resultados con `status` no comprobada más allá del número de tasks).
- 2×50 con una única medida de la línea base.
- No existe en esta máquina ningún producto DSDD válido con datos reales: FitOS (`fitos-docs`) falla con `use one platform per product repository` (exit 2) y los `*-quality/product.yaml` de `Projects/` pertenecen al proceso anterior de calidad (esquema distinto). Las medidas son solo de fixtures.

## Corrección posterior (auditoría v2, B-03)

El fixture no tiene ninguna task en `implementing` (por escenario: 1 integrada, 1 implementada, 2 planificadas, resto `pending`); la etiqueta «3–4 en ejecución» de la primera redacción era incorrecta. La auditoría v2 repitió la medición (2×20: 83,1 s de mediana; `findings` una vez 7,1–8,1 s; deduplicado 3,6 s; 8 hilos 0,56 s) y midió una mezcla con 4 en `implementing`: 5.531 llamadas (266 distintas), 93,0 s de línea base y 4,44 s deduplicado. Falta repetir la medición con la mezcla fijada en el plan (E19).
