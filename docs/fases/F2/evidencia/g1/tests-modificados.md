# Pruebas F1 ajustadas

- `test_snapshot.py`: el producto y la proposal sintéticos incluyen ruta y HEAD de repo, `state` y `base`; se simula la lectura de findings para las pruebas que usaban objetos sintéticos incompletos. Los dos tests de `KeyError` suministran ahora una entrada cruda válida al discriminador y siguen exigiendo que la excepción se propague. La nota de una cancelación se verifica exactamente y se añade otra prueba para el plural.
- `test_snapshot_integration.py`: las aserciones de campos desconocidos de F1 se sustituyen por los campos calculados de F2; el JSON de operación truncado ahora debe producir error localizado, en vez de `not-implemented`.
- `test_snapshot_schema.py`: se actualiza el motivo de `blockers-array` y se comprueban doce nuevos ejemplos inválidos.
- `snapshot_schema_support.py`: se agregan los invariantes F2 al validador de pruebas. Ninguna prueba del harness previo a F1 se modifica.
