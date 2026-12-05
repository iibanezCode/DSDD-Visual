# S4 · Detección

Los comandos exactos, directorio, estado, código y salida completa se recogen en `resultados.json` y `resultados-extra.json`; se ejecutan con `fixtures/probe_detection.py` y `fixtures/probe_detection_extra.py` sobre fixtures aislados. `--root` explícito apuntaba a `small3/docs` en cada variante ensayada.

| Caso | Resultado sin root | Resultado con root |
|---|---|---|
| a docs registrado | 0, producto fixture | 0 |
| b server registrado | 0, producto fixture | 0 |
| c padre común registrado | 0, producto fixture | 0 |
| d padre sin registro | 3, `Cannot discover a DSDD product. Use --root or run setup.` | 0 |
| e docs sin registro | 0, producto fixture | 0 |
| f dos productos registrados bajo el padre | 3, `Multiple products match. Select --root: ...` | 0 |
| g carpeta vacía | 3, `Cannot discover a DSDD product. Use --root or run setup.` | 0 |
| h manifiesto solo en árbol, ausente de HEAD | 0, producto `fixture` desde archivo de trabajo | 0, producto `fixture` desde archivo de trabajo |

El caso h se ejecutó en una copia separada que conserva el archivo en el árbol pero lo elimina del commit; comando y salida están en `manifiesto-no-commiteado.json`. Además, al cambiar el manifiesto del árbol mientras existe otro en HEAD, se observó que prevalece el de HEAD (`resultados-extra.json`). Con `DSDD_ROOT` apuntando a la copia aislada, status terminó con código 0; los dos enlaces de skills resolvieron a la copia y al subir dos niveles se obtiene su raíz. En el código `workspace.discover` considera el repo Git actual, candidatos registrados y manifiestos hermanos cuando existe raíz Git, y filtra por relación con cwd o repos; no hay una regla general de profundidad fija. Para el visor conviene aceptar `--root` explícito y comunicar ambigüedad, sin elegir silenciosamente un candidato; delegar detección al harness evita inventar una búsqueda distinta. Caso de producto real: **PENDIENTE-USUARIO**.
