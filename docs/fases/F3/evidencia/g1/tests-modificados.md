# Pruebas heredadas adaptadas

- `test_snapshot.py`: los tests unitarios que sustituyen Git por objetos simulados llaman a la opción interna `consistency=False`, no expuesta en la CLI. La aserción de `consistency.checked` refleja el contrato nuevo; la prueba con un producto Git real usa la ruta fijada de producción.
- `snapshot_mutation_support.py`: los tests sintéticos de F2 usan la misma opción interna para conservar sus inyecciones sin simular una tabla de refs Git. La ruta fijada se cubre en `test_snapshot_consistency.py` con repositorios reales.
- `snapshot_schema_support.py` y `test_snapshot_schema.py`: se añaden los invariantes de coherencia y los motivos de los cuatro ejemplos inválidos nuevos. Los ejemplos heredados se actualizan al contrato F3.
- `test_snapshot_integration.py` no se modificó; sus repositorios Git reales siguen ejercitando la ruta fijada. Ninguna prueba del harness previa a snapshot se modifica.
