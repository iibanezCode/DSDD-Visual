# Implementación F2

F2 se ha implementado en la worktree de Orca `/Users/igoribanez/orca/workspaces/DSDD/visual-snapshot`, rama `visual-snapshot`, sobre el SHA de F1 `4bce55166cc33ab17bde01a1472682f35eaacb7b`. El commit F2 es `38823f6bda615ec8c5628fc6f9bf79bb6c0efc07`. Este informe es una comprobación de implementación: **no se ha solicitado auditoría independiente**, conforme a la instrucción posterior del usuario, y no se inicia F3.

`snapshot` calcula ahora hallazgos, bloqueos, acciones, fases, operaciones y borradores con errores por alcance; las operaciones y borradores se leen por registro. Se sustituyó la inspección de marcos de pila por validación explícita de forma y se corrigieron los tres casos de YAML mal tipado de F1-V1-02. El esquema y ejemplos se amplían, manteniendo versión experimental 0; el detalle y las lecturas no fijadas están en `docs/snapshot.md` de la rama. El diff está limitado a la lista de F2 y no cambia `docs/workflow.md` ni los módulos del harness prohibidos.

## Ejecución y cobertura

- S0: [huella anterior](evidencia/entorno/antes.txt), [hashes de los archivos sin seguimiento de main](evidencia/entorno/untracked-antes.json), manifiestos previos verificados e [import](evidencia/g1/import-check.txt) desde la worktree; base F1 de 175 IDs.
- S1–S7: contrato, fuentes, validación y documentación en el commit indicado; [ajustes de pruebas F1](evidencia/g1/tests-modificados.md). Los ocho componentes se calculan y los registros truncados se aíslan.
- G2: [registro](evidencia/g2/run.txt), 30 pruebas `OK`, 32,915 s y exit 0. La mutación sistemática ejecutada sobre muestras sintéticas usa las funciones reales de interpretación, con Git y lecturas simulados: 455 mutaciones de proposal, 429 de plan, 104 de findings, 28 de release, 91 de operaciones y 14 de borradores; no hubo excepciones inesperadas ni salida inválida en estas muestras ([resultados](evidencia/formas/mutacion.json)). La prueba comprueba localización y `retryable` de las propuestas de forma inválida; no demuestra exhaustivamente esas propiedades para todos los campos de los demás tipos, ni cubre todas las formas de documentos posibles.
- Los [tres casos concretos F1-V1-02](evidencia/formas/regresion-f1-v1-02.json) se reprodujeron con repos Git temporales: `base: null`, `contracts: 5` y `release.proposals: 5` producen error localizado, exit 0. [Inyecciones](evidencia/equivalencia/caracterizacion-fallos.json): plan YAML inválido, operación truncada, borrador truncado y finding ambiguo. En el caso ambiguo `status` sale 3 y `snapshot` sale 0 con `findings/alpha`; las demás unidades legibles permanecen disponibles.
- Las [comparaciones](evidencia/equivalencia/) reconstruyen fixtures en `/private/tmp/dsdd-visual-f2`; los comandos y la cobertura están en [cobertura](evidencia/equivalencia/cobertura.md).
- G1 final y huellas posteriores se registran en la tabla. Los 158 tests anteriores al snapshot no se modificaron. Las pruebas manuales de F0 y el producto real siguen pendientes del usuario.

## Criterios

| ID | Estado | Evidencia y límites |
| --- | --- | --- |
| F2-A1 | Cumple | 188 pruebas `OK`, 455,971 s, exit 0 y 175 IDs anteriores conservados; [G1](evidencia/g1/run-final.txt), [resumen e IDs](evidencia/g1/resumen.json) y [tests modificados](evidencia/g1/tests-modificados.md). |
| F2-A2 | Cumple | 20 lecturas, 264 archivos sin cambios; también se comprobó estado ausente sin creación; [20 lecturas](evidencia/no-escritura/resultado.json), incluyendo operations, drafts y locks. |
| F2-A3 | Cumple | G2 y [resultados de esquema](evidencia/schema/resultados.json); se añadieron 12 ejemplos inválidos nuevos, además de los heredados actualizados. |
| F2-A4 | No verificado íntegramente | Siete fixtures sin diferencias, más cinco comparaciones de sprints y cuatro inyecciones; quedan combinaciones sintéticas sin demostrar; [Comparaciones e inyecciones](evidencia/equivalencia/); cobertura limitada a los fixtures descritos. |
| F2-A5 | No verificado íntegramente | Los tres casos nombrados pasan y 1.121 mutaciones no produjeron excepciones inesperadas o salida inválida; no se ha demostrado localización, `retryable` y conservación de todas las demás unidades en cada mutación de todos los tipos. Los fallos de programación con entrada válida se prueban en G2. |
| F2-A6 | Cumple | Discriminador explícito; [búsqueda de pila](evidencia/formas/busqueda-pila.txt), pruebas de `KeyError` con entrada válida y regresiones. |
| F2-A7 | No verificado íntegramente | G2 y fixtures comprueban dependencia, hallazgo con fase, acción, y fallo de hallazgos. No se cubren exhaustivamente combinaciones de dependencias con estado ilegible ni todos los estados posibles. |
| F2-A8 | No cumple | Findings y fases se cubren con G2 y fixture con fase acreditada; si falla la lectura de findings, `phases.blocked_by` es `null` para representar desconocimiento, ampliación respecto al objeto obligatorio del plan. No se han demostrado todas las combinaciones de finding en task integrada/cancelada o fase no acreditada. |
| F2-A9 | No verificado íntegramente | G2, operaciones reales role/question/blocked y registros sintéticos running/interrupted/deliver; no se ha demostrado una interrupción real ni la asociación acreditada de los cuatro subcomandos con fixtures independientes. |
| F2-A10 | No verificado íntegramente | Coinciden hashes de ficheros sin seguimiento, estados Git, archivos DSDD-2 e inventarios; para estado y caché se guardaron tamaño y fecha, no el hash previo del contenido; [Antes](evidencia/entorno/antes.txt), [después](evidencia/entorno/despues.txt) y [comparación](evidencia/entorno/comparacion.txt). |
| F2-A11 | Cumple | 41 archivos dentro de la lista permitida, `docs/workflow.md` sin cambios; `status` y `validate` idénticos en seis fixtures; [Diff y lista permitida](evidencia/git/), [salidas previas](evidencia/no-regresion/); `docs/workflow.md` no se modifica. |
| F2-A12 | Cumple | `docs/snapshot.md` documenta fuentes, límites, forma y ausencia de coherencia; plural de sprints probado. La representación `blocked_by: null` se explica en A8. |
| F2-A13 | No verificado íntegramente | Commit y entregables presentes; manifiestos F0/F1 y F2 verificables. La puerta independiente no se ha solicitado, por instrucción del usuario; el ancla se limita a este commit y al estado capturado. |

## Límites

`phases.ready` no se calcula, no se infiere obsolescencia ni se identifica la confirmación de entrega y `consistency.checked` permanece `false`. Cuando los findings de una proposal fallan, se ha ampliado `blocked_by` para permitir `null`: el plan prescribía un objeto, pero emitir `{}` habría afirmado incorrectamente que no había bloqueos conocidos. El estado real y la caché se inventariaron antes mediante nombre, tamaño y fecha, sin hash de contenido previo; esto limita la demostración estricta de preservación byte a byte aunque el trabajo se ejecutó con estado aislado. No se han tocado productos reales, ni las otras worktrees, ni se ha iniciado F3. Las suites y fixtures añadieron 58 entradas bajo `/tmp/dsdd-suite-resources-<uid>`; no se han limpiado.
