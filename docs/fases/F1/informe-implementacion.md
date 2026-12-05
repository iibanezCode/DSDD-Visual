# Implementación F1: snapshot experimental

F1 está implementada para revisión independiente; **no existe todavía un OK de la puerta F1**. Se creó con Orca la worktree `/Users/igoribanez/orca/workspaces/DSDD/visual-snapshot`, rama `visual-snapshot`, desde `8b2a58b5ae3cf92352866833d7c455b54770070e`. Su HEAD final es `4bce55166cc33ab17bde01a1472682f35eaacb7b`; los cinco commits figuran en [git/log.txt](evidencia/git/log.txt). No se ha comenzado F2.

El subcomando `snapshot` es de solo lectura y entrega JSON incluso sin `--json`; expone producto, proposals, tasks y sprints con errores por alcance, y preserva explícitamente como desconocidos los datos de fases posteriores. El esquema experimental y 14 ejemplos se guardan en `reference/`; el contrato y sus límites se explican en `docs/snapshot.md`. Los cambios de producción, pruebas y documentación están enumerados en [diff-stat](evidencia/git/diff-stat.txt); `cli.py` solo añade el registro y despacho y cambia la línea de inclusión en solo lectura ([diff](evidencia/git/cli-diff.txt)). No se editaron pruebas anteriores.

## Pasos y verificaciones

- S0: [huella anterior](evidencia/entorno/antes.txt); se usó una rama y worktree nueva registrada en el repositorio DSDD, sin tocar las existentes. `dsdd` se importó desde la worktree ([import-check](evidencia/g1/import-check.txt)).
- S1–S3: contrato, ejemplos, comando y límites de error en los commits indicados. No se añadieron dependencias de ejecución.
- S4: [G2](evidencia/g2/run-final.txt), 17 pruebas `OK`, incluido un producto Git sintético, orden de fechas y prioridades, errores parciales y 20 lecturas sin escritura.
- S5: [comparaciones](evidencia/equivalencia/) reconstruidas usando `fixtures/build_f1_fixture.py`, [no regresión](evidencia/no-regresion/), [inyecciones](evidencia/errores/) y [no escritura](evidencia/no-escritura/reconstruido.json). En el fixture pequeño 20 ejecuciones devolvieron 0, con 95 ficheros antes y después, 3 operaciones y 7 locks sin cambios.
- S6–S7: G1 final corrió sola sobre el SHA final con 175 pruebas `OK`, 446,123 s y exit 0; sus 158 IDs previos coinciden con la línea base ([resumen](evidencia/g1/resumen.json)). Las huellas posteriores se registran en las evidencias enlazadas; los hallazgos que corresponden a fases posteriores están en [hallazgos-para-F2](hallazgos-para-F2.md).

La comparación de operaciones truncadas revela una excepción deliberada a la frase genérica de A4: `status` falla con exit 2, mientras F1 no lee operaciones y devuelve éxito con el componente `not-implemented`, tal como exige el caso concreto S4 del plan. La construcción inicial de un custom con role y una dependencia no satisfecha falló; el intento, su causa y el fixture reconstruido se conservan en [cobertura](evidencia/equivalencia/cobertura.md). No se afirma cobertura exhaustiva de refs extra, interrupciones ni hallazgos ambiguos.

## Criterios de implementación

| Criterio | Resultado | Evidencia y límites |
| --- | --- | --- |
| F1-A1 | Cumple | 175 `OK`, 446,123 s, 158 IDs previos conservados; G1 final aislada, [registro](evidencia/g1/run-final5.txt) y [resumen](evidencia/g1/resumen.json). |
| F1-A2 | Cumple | [20 lecturas](evidencia/no-escritura/reconstruido.json) y G2. La comprobación de checkout y bytecode figura en [git](evidencia/git/). |
| F1-A3 | Cumple | [Ejemplos](evidencia/schema/resultados.json), G2 y [salidas reales](evidencia/contrato/escaneo.json); el validador cubre el subconjunto documentado. |
| F1-A4 | No cumple literalmente | Diferencias vacías en [small, barrier, delivery, custom, e19 y closed](evidencia/equivalencia/), con cobertura no exhaustiva declarada; excepción de operaciones explicada arriba. |
| F1-A5 | Cumple | [Errores globales](evidencia/errores/globales.json), [semánticos](evidencia/errores/semantica-final.json) y G2 incluyen excepción inesperada, planes con YAML inválido, sin state, vacío y estado desconocido. |
| F1-A6 | Cumple | La prueba real de G2 invierte fechas y verifica orden de prioridades y documento; [registro](evidencia/g2/run-final.txt). |
| F1-A7 | Cumple | Pruebas G2 de checkout limpio, modificado, sin seguimiento y sin Git; [captura del SHA final](evidencia/harness/clean.json). |
| F1-A8 | No verificado íntegramente | [Antes](evidencia/entorno/antes.txt), [después](evidencia/entorno/despues.txt) y [comparación](evidencia/entorno/comparacion.txt) coinciden en HEAD, estado Git, hashes de tres archivos de DSDD-2 e inventarios de estado y caché; estos últimos usan tamaño y fecha y el contenido de los archivos sin seguimiento de main no se hasheó antes. Las pruebas crearon 198 entradas bajo `/tmp/dsdd-suite-resources-<uid>`; no se limpiaron. |
| F1-A9 | Cumple | [Diff](evidencia/git/diff-stat.txt), [CLI](evidencia/git/cli-diff.txt), [comparaciones de comandos](evidencia/no-regresion/) y G1. |
| F1-A10 | Cumple | [Escaneo](evidencia/contrato/escaneo.json) y pruebas G2 de null, banderas y componentes futuros. |
| F1-A11 | Cumple | [Revisión de coherencia](evidencia/contrato/revision-coherencia.md) y `docs/snapshot.md`; no se promete atomicidad. |
| F1-A12 | No verificado íntegramente | El árbol y los commits figuran en [git](evidencia/git/), la huella de F0 se comprueba después y este informe y los hallazgos existen; falta evidencia persistida de comprobación del manifiesto F0 **antes** de F1 y falta auditoría independiente. [Manifiesto F1](evidencia/manifiesto-sha256.txt). |

## Observaciones para revisión

La auditoría debería verificar particularmente la reutilización de `task_status` y las fronteras estrechas que distinguen sus `KeyError` de programación de registros malformados; la distinción entre plan ausente y mapping vacío; las reglas de sprints y sus cancelaciones; y las salidas de `status`/`validate` contra base. Los cambios se dejan revisables en la rama, sin integrar ni modificar el checkout principal. `docs/workflow.md` también tiene cambios no confirmados en DSDD-2: una integración posterior debe resolverlos cuidadosamente, sin sobrescribirlos.
