# S1 automatizado

Se sirvió `fixtures/s1/board.html` por `127.0.0.1:18743`, se abrió una pestaña de Orca 1.4.290 y se cerró al terminar; también se detuvo el servidor. El código y cada comando, salida y captura están en `fixtures/s1/measure.py`, `mediciones.json`, `primer-intento.json` y `screenshot-{600,900,1400}.png`.

| Ancho | scrollWidth / clientWidth | scrollHeight / clientHeight | scrollLeft / scrollTop tras eval | top cabecera / contenedor | left lane / contenedor | documentScrollWidth |
|---:|---:|---:|---:|---:|---:|---:|
| 600 | 1600 / 600 | 1191 / 800 | 400 / 391 | 0 / 0 | 0 / 0 | 600 |
| 900 | 1600 / 900 | 1191 / 800 | 400 / 391 | 0 / 0 | 0 / 0 | 900 |
| 1400 | 1600 / 1400 | 1191 / 800 | 200 / 391 | 0 / 0 | 0 / 0 | 1400 |

En los tres casos la consola consultada estaba vacía. `orca scroll --direction right` devolvió `--direction must be "up" or "down"`; `scroll down` devolvió éxito pero no cambió el desplazamiento del contenedor. Se usó `scrollBy` por `eval`. El primer intento de captura con `--path` falló porque no existe esa opción; se repitió con `screenshot` y se copiaron los archivos indicados por Orca. La CLI no prueba gestos físicos, el ancho real del panel ni el juicio visual: véase el protocolo pendiente.
