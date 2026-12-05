# Estado de las fases

| Fase | Estado | Evidencia validada | Validación |
|---|---|---|---|
| F0 | OK técnico | Manifiesto SHA-256 `3df362a617b1050dfb891e115b45770c95f77f18bdbb7d44654ef0831caf9025`; DSDD `8b2a58b` | [OpenCode](F0/auditoria-opencode.md); [cierre](F0/cierre.md) |
| F1 | OK técnico | `4bce55166cc33ab17bde01a1472682f35eaacb7b`; manifiesto `3aa1746c09e3d7ea75e183f2840fcb6935a04d4fc1922cf6df96f68778b1c8c3` | [OpenCode](F1/auditoria-opencode.md); [cierre](F1/cierre.md) |
| F2–F5 | Implementadas | Sin cierre por fase; auditadas al final, junto con F6 | [Auditoría final](../auditoria-opencode-final.md): OK con reservas |
| F6 | Informe de aceptación entregado | [Informe](F6/informe-aceptacion.md); evidencia en `F6/evidencia/` | [Auditoría final](../auditoria-opencode-final.md) y verificaciones de las correcciones ([1](F6/evidencia/verificacion-hallazgos/informe.md), [2](F6/evidencia/verificacion-hallazgos-2/informe.md)) |

DSDD fijado en `e8cb909` (`compat/dsdd.json`, `auditado: false`). La auditoría final es **OK con reservas**: corregidos H-01, H-02, M-05, M-07 y F6-H-01; quedan abiertos M-01, M-02, M-04, M-06, B-04, F6-H-03 y F6-H-04 (detalle en el informe de aceptación).

Siguen pendientes la comprobación manual de panel, trackpad y apariencia (A24), la instalación fría con red y la validación con un producto DSDD real (piloto: FitOS).
