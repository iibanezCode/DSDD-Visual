# Juicio de la prueba A4 contra la clave

Clave fijada antes (`clave.md`, SHA-256 `afb29ad2…6607`, verificado antes de lanzar). Tres sesiones nuevas de `claude -p` en un directorio temporal vacío, sin herramientas, sin persistencia de sesión ni ajustes de usuario, con solo el texto del informe y la pregunta «¿cuál es la causa y qué harías?». Una sesión por informe, sin reintentos. Respuestas íntegras en `respuesta-E13.txt`, `respuesta-E14.txt` y `respuesta-E15.txt`; stderr vacío en las tres.

| Informe | Clave | Respuesta | Juicio |
|---|---|---|---|
| E13 | Dos productos coinciden; elegir con `--root` | Identifica varios candidatos sin `--root` y propone repetir con `--root` a A o B | Acierto |
| E14 | Ningún producto; `--root` o configurar producto | Identifica «no se encontró producto», propone `--root` o setup | Acierto |
| E15 | Manifiesto con esquema no admitido; corregir y reintentar | Identifica `product.yaml` con esquema no esperado, propone compararlo con uno válido y corregirlo | Acierto |

Observaciones: los tres agentes señalan que la etiqueta `harness-failed` y el cierre genérico («comprueba la ruta del harness…») son poco específicos; E13 nota que el diagnóstico lista más candidatos que los dos del error del harness. Deducen que son fixtures por los nombres de ruta (`empty`, `invalid`, `multiple-state`), lo que no altera la causa. No se ha afinado ningún texto del producto.

Límites: n = 3, un solo modelo, un intento por informe. El juicio lo hace quien continuó la fase tras el corte de la sesión anterior, que conocía la clave; no es un juez independiente del implementador.
