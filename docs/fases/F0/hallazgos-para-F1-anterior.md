# Hallazgos para el detalle de F1

- La línea base ejecutada en el clon independiente de `8b2a58b5ae3cf92352866833d7c455b54770070e` fue 158/158 `OK` en ambas ejecuciones (468,741 y 555,027 s), con carga adicional; no se observaron saltos ni fallos. El detalle de F1 debe repetir G1 y no tomar estos tiempos como un presupuesto garantizado.
- E19 demuestra tres tasks `implementing` mediante un plan de dos fases y la implementación de la primera; también hay estados `integrated`, `implemented`, `planned`, `cancelled`, dependencias bloqueadas y hallazgo de fase. El preset se reconstruyó dos veces con status normalizados iguales, pero el generador todavía no cubre el contrato general parametrizable ni se ha probado la suite de client. No depender de capacidades no verificadas.
- S4: delegar la detección en el harness o aceptar `--root`; la detección depende de registro, repo y relación con cwd, no de un límite simple de niveles. Si hay varios productos, pedir selección. El producto real sigue pendiente de usuario.
- S5: selección y cierre se registran como `blocked` y se distinguen en el texto del blocker; no se observó un campo estructurado de tipo de confirmación. El visor no debería atribuir un subtipo fiable a partir solo de `state`.
- S6: el barrido de hallazgo mostró 125/179 salidas mixtas en posiciones instrumentadas; el truncado de operaciones produjo errores de lectura. Son casos sintéticos y una distribución de barreras, no una tasa de producción. F3 necesita fijar y comparar todas las fuentes relevantes y probar cambios entre lecturas, ABA y JSON parcial. Los borradores de proposal usan `<state>/drafts/<product.key>/<ref>.json`.
- S7: Orca expone identidad y workspace, pero no se demostró una relación inyectiva y determinista de sesión a task. Mostrar nivel workspace sin atribuir una task.
- S1: en Orca 1.4.290 la CLI no aceptó `scroll right` y `scroll down` no movió el contenedor; `eval` sí lo hizo. Los tres tamaños cumplieron las mediciones automatizadas. Panel real, trackpad y aspecto siguen `PENDIENTE-USUARIO` antes de F5.
- `uv` necesitó salida de red fuera del sandbox para calentar una caché nueva; las mediciones y el error inicial están en `evidencia/uv/`.

No iniciar F1 hasta la auditoría y el cierre previstos en el plan. Véanse `informe-implementacion.md`, las evidencias enlazadas allí y el manifiesto.
