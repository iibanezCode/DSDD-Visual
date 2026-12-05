# F0 · Informe de implementación

Se prepararon fixtures y evidencias aisladas y se ejecutaron las comprobaciones descritas abajo. La continuación amplió el generador, ejercitó client y repitió S6 y G1; el informe anterior se conserva en `informe-implementacion-anterior.md`. **F0 no está cerrada ni aprobada**: la auditoría independiente sigue pendiente y hay una desviación de ubicación de la worktree de línea base. No se crearon commits ni ramas en DSDD.

## Entorno y preservación

La referencia es `8b2a58b5ae3cf92352866833d7c455b54770070e`. En vez de registrar una worktree en el `.git` del checkout principal, se creó `/private/tmp/dsdd-visual-f0/baseline-linked`, detached y vinculada al clon desechable `/private/tmp/dsdd-visual-f0/baseline`. `evidencia/entorno/equivalencia-clon.json` confirma que principal y clon tienen el mismo commit, árbol Git `b39921a80c55faa5c86a3ffc271555bdcdef9478`, 94 archivos versionados y ningún cambio versionado; `baseline/linked-entorno.json` confirma HEAD, limpieza e importación desde la worktree. El contenido versionado es equivalente; la ubicación, repositorio común y metadatos Git no son idénticos a los prescritos. Las huellas del principal, DSDD-2, contenido de sus tres archivos de trabajo, ramas, worktrees, estado y caché reales coinciden antes y después de ambas tandas; los recursos temporales compartidos pasaron de 363 a 469 y luego a 574 entradas. Método y resultados en `evidencia/entorno/`; se preservó `.DS_Store` preexistente y no se modificó ningún producto real.

## Trabajos y resultados

| Trabajo | Resultado y evidencia |
|---|---|
| W0/W9 | Huellas coincidentes; worktree vinculada exclusivamente al clon en scratch, ninguna registrada en el principal. `evidencia/entorno/`. |
| W1 | Dos suites consecutivas en esa worktree: 158 pruebas, 0 fallos/errores/saltos, `OK`; 541,365 y 485,912 s. Los ensayos de fixtures se ejecutaron simultáneamente y afectan los tiempos. Se conservan las dos suites anteriores del clon. `evidencia/baseline/`. |
| W2 | Dos E19, `h` e `i`, con status normalizados idénticos y rechazo de ruta prohibida; `verify_fixture.py` devuelve 0 en `h`. Client se planificó, implementó e integró y se ejecutó su suite. Parametrización y límites: `evidencia/generador/limites.md`; herramientas en `fixtures/`. |
| W3 | Casos S4 de detección y enlaces de skills: `evidencia/s4/informe.md` y salidas completas. Producto real pendiente de usuario. |
| W4 | Selección y cierre de `deliver` reproducidos como bloqueos distintos, con registros y status: `evidencia/s5/`. |
| W5 | Barridos C1–C5 completos con copia fresca por intento, 50 intentos C6 y lecturas antes/observada/después: `evidencia/s6/`. C1, C2 y C5 ejecutan el harness; C3 y C4 son sintéticos como prescribe el caso. |
| W6 | Inventario de estructura Orca y metadatos sin contenido de conversaciones; Codex y OpenCode disponen de datos de directorio en sus metadatos examinados, pero no se demostró asociación inyectiva y determinista sesión↔task. `evidencia/s7/`. |
| W7 | uv frío offline falló como se esperaba; red del sandbox falló por DNS y la repetición con acceso de red y caché nueva funcionó. Diez mediciones calientes y ausencia de bytecode: `evidencia/uv/`. |
| W8 | Tablero local medido en tres anchos, capturas y consola; se usó `eval` para desplazamiento del contenedor. Pestaña y servidor cerrados. Protocolo manual pendiente: `evidencia/s1/`. |

## Criterios

| Criterio | Resultado | Evidencia y límite |
|---|---|---|
| F0-A1 | **Cumple funcionalmente, con desviación literal** | Dos G1 completas en worktree detached limpia; commit y árbol cotejados con el principal. La worktree se vincula al clon aislado y no a la ruta/repositorio común literales del plan; el auditor debe valorar los metadatos Git distintos. `evidencia/baseline/resumen-continuacion.json` y `evidencia/entorno/equivalencia-clon.json`. |
| F0-A2 | **Cumple** | `evidencia/generador/diff-continuacion.txt` está vacío y `rechazo-ruta-continuacion.txt` registra salida 2; la interfaz parametrizada y sus límites están en `limites.md`. |
| F0-A3 | **Cumple** | `e19-h-status.json`, `e19-h-verificacion.json`, `e19-h-fixture.json`, `client-check-build.log` y `client-junit.xml`; también se ejecutó la suite server en S5. |
| F0-A4 | **Cumple las mediciones, sujeto a auditoría** | S4 y S5 documentados; S6 barre todas las posiciones con copia fresca, mutaciones del harness cuando corresponde y C6 en proceso separado; S7 declara explícitamente la asociación no demostrada. `evidencia/s4/`–`s7/`. |
| F0-A5 | **Cumple** | `evidencia/uv/informe.md`, resultados completos y bytecode ausente. |
| F0-A6 | **Cumple lo automatizado** | `evidencia/s1/informe.md`, mediciones y capturas; el protocolo humano sigue `PENDIENTE-USUARIO`. |
| F0-A7 | **Cumple la preservación observada, con desviación** | `evidencia/entorno/`: ramas y árboles de DSDD idénticos; la worktree se registró solo en el clon aislado, no en el principal, y `.DS_Store` del visor era preexistente. |
| F0-A8 | **Cumple** | Huellas de estado/caché iguales y efectos temporales anotados en `evidencia/entorno/comparacion.txt`. |
| F0-A9 | **Cumple** | `evidencia/manifiesto-sha256.txt` cubre los entregables y este informe; `hallazgos-para-F1.md` contiene la salida hacia F1. La comprobación de hashes se ejecutó al cierre. |

## Desviaciones, huecos y revisión

La worktree se vinculó al clon independiente para no escribir en el checkout principal; se corroboró la igualdad del árbol pero no la identidad de metadatos Git. La primera construcción `small` y la primera E19 fallaron al serializar bytes y se conservaron sus logs; se corrigió y reconstruyó. La primera comparación E19 difería por un ID de hallazgo aleatorio y se amplió el normalizador; se conservaron las dos etapas. Se ampliaron y probaron parámetros, incluidos borradores y operaciones; las dependencias se limitan a un repo, `planning`, interrupciones y refs extra se marcan sintéticos, y no se han probado todas las combinaciones ni hallazgos ambiguos. La correspondencia real sesión↔task y el producto real siguen sin verificarse. Las pruebas manuales de panel y trackpad no se realizaron. No se pretende un OK técnico ni se inicia F1; la auditoría debe verificar los hashes antes y después y reevaluar todos los criterios según el plan.

El listado y SHA-256 de cada entregable están en `evidencia/manifiesto-sha256.txt`; los resultados voluminosos, repos y cachés temporales siguen en `/private/tmp/dsdd-visual-f0` para auditoría. Los comandos exactos están en los scripts, registros JSON y logs enlazados en cada informe.
