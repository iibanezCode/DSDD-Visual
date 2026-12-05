# Cobertura y reconstrucción

Los JSON `*-reconstruido.json` comparan `status` y `snapshot` tras construir fixtures en `/private/tmp/dsdd-visual-f1` con `fixtures/build_f1_fixture.py` y el harness base de F0. Se comparan identidad, state y commit con `status`, priority y depends_on con la proposal confirmada y sprint/ready_to_test con status. Los scripts registran comandos, salidas y diferencias. Los JSON `*-final.json` previos corresponden a fixtures F0 existentes y a un SHA anterior; no se usan como ancla del SHA final.

La primera construcción custom con dependencias y operación role falló: T05 debía estar implementada antes de solicitar el rol. Se conserva `build-custom.txt`; se reconstruyó como `fx-custom2` sin operaciones, con dependencia y dos sprints, y se comprueba por separado la operación truncada. El generador no cubre por sí solo todos los casos de refs, interrupciones y hallazgos ambiguos; no se afirma cobertura exhaustiva. La prueba G2 genera propuestas con fechas invertidas y fallos reales.

En operaciones truncadas `status` falla y F1 produce una salida válida con operaciones `not-implemented`, sin error de componente: esto cumple la instrucción específica de S4 de no leer operaciones, pero es una excepción a la redacción general de F1-A4 sobre errores donde falla status. No se presenta como cumplimiento literal total de esa frase.
