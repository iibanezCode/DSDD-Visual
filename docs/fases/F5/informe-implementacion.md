# F5: implementación y autoverificación

El visor local muestra tablero por repositorio y propuesta, siete etapas y una columna adicional para estados desconocidos, avisos, zonas desplegables y estado del ciclo. El modelo es JavaScript puro y el DOM se construye con texto; el servidor sirve una lista cerrada de recursos. F2, F3, F4 y F5 no tienen auditoría independiente; esta es una autoverificación, no una validación. DSDD se ejecutó desde el clon aislado del pin `d598d18aa522a1152371d7b8d2ac8b72c1ed3383`.

## Resultados por criterio

| Criterio | Resultado | Evidencia y límites |
|---|---|---|
| F5-A1 | No verificado íntegramente | [G3](evidencia/g3/) 36 pruebas, 0 fallos, tres veces; [navegador](evidencia/navegador/mediciones.json) tres repeticiones del escenario disponible, no todos los escenarios exigidos por §7. |
| F5-A2 | No verificado íntegramente | CSP, cabeceras, revisión estática y título hostil literal sin ejecución; falta la batería hostil completa en todos los campos. |
| F5-A3 | No verificado íntegramente | A 600, 900 y 1400 hay desbordamiento solo dentro del tablero; ambos ejes se desplazan, posiciones sticky computadas y desviación medida de 1 px (borde), no 0 px literal; faltan wide8 y tall específicos. |
| F5-A4 | No verificado íntegramente | Modelo y E2E cubren avisos y dependencias; faltan comprobaciones DOM de todos los tipos, estilos y casos de edad. |
| F5-A5 | No verificado íntegramente | Zonas, sprints y contadores implementados; faltan varias combinaciones normativas en pruebas. |
| F5-A6 | No verificado íntegramente | Modelo cubre conservación y ambos timeout; faltan pruebas de navegador para parcial, desconexión, refresco y selección activa. |
| F5-A7 | No verificado íntegramente | Orca 1.4.290: pestañas propias cerradas, capturas, snapshot y consola vacía; no se ejecutaron todos los escenarios prescritos. |
| F5-A8 | Cumple para el E2E aislado | [E2E](evidencia/e2e/resultado.txt): 40 tarjetas para 40 tareas, 3 implementando y una en cada estado requerido, hallazgo y dependencia visibles, sin errores de consola; 407 archivos incluyendo Git idénticos. No es un producto real. |
| F5-A9 | Cumple | Suite de rutas y documentación pasa; único módulo Python de F4 modificado: `server.py`. |
| F5-A10 | Cumple con alcance medido | [Comparación](evidencia/entorno/comparacion.txt): 603 archivos preexistentes idénticos, estado y caché reales, HEAD, worktrees y estados ajenos iguales; 35 archivos de contrato coinciden con el pin. No se hicieron commits ni git add. |
| F5-A11 | No verificado íntegramente | Entregables y manifiesto presentes; no se ha completado la revisión exhaustiva de atribución ni la batería de navegador. |

## Pasos y reproducción

S0: [huella inicial](evidencia/entorno/antes.txt), base de F4: 29 pruebas sin fallos; clon y caché aislados en `/private/tmp/dsdd-visual-f5`. S1–S3: modelo, vista, estilos, rutas y pruebas en `src/dsdd_visual/static/`, `server.py` y `tests/`. S4: `PYTHONPATH=src python scripts/browser_check.py --repeat 3` necesita el runtime de Orca y permisos de loopback; el script cubre un subconjunto, no los 12 escenarios del plan. S5: `PYTHONPATH=src python tests/support/e2e_board.py`, con fixture E19 generado por la copia adaptada del generador en `/private/tmp/dsdd-visual-f5/build.py`, `uv` offline y herramienta instalada en el directorio temporal; la salida es [resultado.txt](evidencia/e2e/resultado.txt). S6: `PYTHONPATH=src python -m unittest discover -s tests -v` tres veces, con configuración, caché y directorio temporal aislados; [run-1](evidencia/g3/run-1.txt), [run-2](evidencia/g3/run-2.txt), [run-3](evidencia/g3/run-3.txt). El caso adicional de regresión comprueba prioridad de avisos y contadores desconocidos.

## Pendiente y desviaciones

El arnés de navegador no implementa todavía los escenarios `mix`, `wide8`, `tall`, `partial`, `failed`, `live`, `refresh`, `stall`, `a11y` y `render` completos, ni todas las sondas previstas: debe ampliarse antes de afirmar los criterios afectados. El sticky queda a 1 px del borde exterior del contenedor, que tiene borde; no se afirma cumplimiento literal de 0 px. La prueba de texto hostil solo cubre un título. La suite combina 14 casos de modelo en un test Python y no reproduce todos los identificadores T200–T219 individualmente. No se han probado trackpad, panel real, zoom 200 %, VoiceOver, apariencia humana, otros navegadores ni producto real. Tampoco se ha integrado la rama DSDD ni hecho el primer commit de DSDD-Visual. El presupuesto interno de F3 no limita discovery ni lecturas de ficheros; el plazo externo de F4 sigue siendo necesario. `phases.ready`, `blocked_by: null` y campos no producidos se mantienen desconocidos.
