# F0 · Informe de implementación

Se prepararon fixtures y evidencias aisladas y se ejecutaron las comprobaciones descritas abajo. **F0 no está cerrada ni aprobada**: la auditoría independiente sigue pendiente y hay desviaciones concretas respecto del plan. No se crearon commits ni ramas en DSDD.

## Entorno y preservación

La referencia es `8b2a58b5ae3cf92352866833d7c455b54770070e`. En vez de registrar una worktree enlazada en el `.git` del checkout principal, se usó el clon independiente y detached `/private/tmp/dsdd-visual-f0/baseline`, respetando la instrucción de no modificar ese checkout. La importación se verificó en `evidencia/baseline/import-check.txt`. El clon quedó limpio. Las huellas de checkout principal, DSDD-2, contenido de sus tres archivos de trabajo, ramas, worktrees, estado y caché reales coinciden antes y después; los recursos temporales compartidos pasaron de 363 a 469 entradas. Método y resultados: `evidencia/entorno/{antes,despues,comparacion}.txt`; efectos y preservación de `.DS_Store` preexistente constan allí. No se ha modificado ningún producto real.

## Trabajos y resultados

| Trabajo | Resultado y evidencia |
|---|---|
| W0/W9 | Huellas coincidentes; copia independiente en scratch, no worktree registrada. `evidencia/entorno/`. |
| W1 | Dos suites consecutivas: 158 pruebas, 0 fallos/errores/saltos, `OK`; 468,741 y 555,027 s. Los ensayos de fixtures se ejecutaron simultáneamente y afectan los tiempos. `evidencia/baseline/`. |
| W2 | Dos E19 actuales, `f` y `g`, con status normalizados idénticos y rechazo de ruta prohibida; `verify_fixture.py` devuelve 0 en `f`. Mezcla y limitaciones en `evidencia/generador/limites.md`; herramientas en `fixtures/`. |
| W3 | Casos S4 de detección y enlaces de skills: `evidencia/s4/informe.md` y salidas completas. Producto real pendiente de usuario. |
| W4 | Selección y cierre de `deliver` reproducidos como bloqueos distintos, con registros y status: `evidencia/s5/`. |
| W5 | Barridos C1–C5 y 50 intentos C6, con resultados y tasas: `evidencia/s6/`. C2/C3/C5 reproducen refs, no ejecutan el comando completo durante cada barrera; se restaura un fixture por caso en vez de copiarlo por intento. |
| W6 | Inventario de estructura Orca sin contenido de conversaciones; no se demostró la asociación inyectiva y determinista sesión↔task. `evidencia/s7/`. |
| W7 | uv frío offline falló como se esperaba; red del sandbox falló por DNS y la repetición con acceso de red y caché nueva funcionó. Diez mediciones calientes y ausencia de bytecode: `evidencia/uv/`. |
| W8 | Tablero local medido en tres anchos, capturas y consola; se usó `eval` para desplazamiento del contenedor. Pestaña y servidor cerrados. Protocolo manual pendiente: `evidencia/s1/`. |

## Criterios

| Criterio | Resultado | Evidencia y límite |
|---|---|---|
| F0-A1 | **No cumple literalmente** | Dos G1 limpias y sin fallos, pero en clon Git independiente, no en la worktree vinculada requerida: `evidencia/baseline/`. La desviación protege el checkout principal. |
| F0-A2 | **Cumple la comparación y el rechazo** | `evidencia/generador/diff-normalizado-actual.txt` está vacío y `rechazo-ruta.txt` registra salida 2. El contrato parametrizable general sigue incompleto: `limites.md`. |
| F0-A3 | **Cumple los conteos observados** | `e19-f-status.json`, `e19-f-resumen.json`, y `e19-f-fixture.json`; suite client y capacidades generales del generador no ejercitadas. |
| F0-A4 | **No cumple íntegramente** | S4/S5 y tasas S6 documentadas; S6 reproduce varias refs en vez de ejecutar todas las mutaciones con el harness por barrera y restaura el fixture en vez de copiarlo; S7 no demuestra asociación. `evidencia/s4/`–`s7/`. |
| F0-A5 | **Cumple** | `evidencia/uv/informe.md`, resultados completos y bytecode ausente. |
| F0-A6 | **Cumple lo automatizado** | `evidencia/s1/informe.md`, mediciones y capturas; el protocolo humano sigue `PENDIENTE-USUARIO`. |
| F0-A7 | **Cumple la preservación observada, con desviación** | `evidencia/entorno/`: ramas y árboles de DSDD idénticos; no se registró la worktree prevista y `.DS_Store` del visor era preexistente. |
| F0-A8 | **Cumple** | Huellas de estado/caché iguales y efectos temporales anotados en `evidencia/entorno/comparacion.txt`. |
| F0-A9 | **Cumple** | `evidencia/manifiesto-sha256.txt` cubre los entregables y este informe; `hallazgos-para-F1.md` contiene la salida hacia F1. La comprobación de hashes se ejecutó al cierre. |

## Desviaciones, huecos y revisión

El clon independiente sustituye la worktree enlazada; la primera construcción `small` y la primera E19 fallaron al serializar bytes y se conservaron sus logs; se corrigió y reconstruyó. La primera comparación E19 difería por un ID de hallazgo aleatorio y se amplió el normalizador; se conservaron las dos etapas. La suite de client, los parámetros generales del generador, la correspondencia real sesión↔task y producto real no están verificados. El generador no cumple aún todas las dimensiones parametrizables de W2, aunque satisface la mezcla medida; el auditor debe revisar ese alcance y ejecutar su propia reconstrucción. Las pruebas manuales de panel y trackpad no se realizaron. No se pretende un OK técnico ni se inicia F1; la auditoría debe verificar los hashes antes y después y reevaluar todos los criterios según el plan.

El listado y SHA-256 de cada entregable están en `evidencia/manifiesto-sha256.txt`; los resultados voluminosos, repos y cachés temporales siguen en `/private/tmp/dsdd-visual-f0` para auditoría. Los comandos exactos están en los scripts, registros JSON y logs enlazados en cada informe.
