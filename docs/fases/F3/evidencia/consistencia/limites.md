# Límites de coherencia

La igualdad de huellas solo significa que no se observó diferencia entre los extremos. `test_aba_is_a_documented_limit` mueve la rama y la restaura entre ambos momentos; `test_file_replacement_deletion_and_metadata_aba` reescribe contenido con igual tamaño y restaura `mtime_ns`. Ambos muestran un cambio no detectado. Las lecturas de estado no son fijadas, y la identidad del producto no se redescubre entre intentos.

La prueba de descarte usa un lector sintético que emite un error y cambia el estado durante el primer intento; demuestra el descarte de resultado, pero no reproduce una operación JSON truncada real durante una instantánea completa. La evidencia de reintento de integración usa repos Git reales con una barrera determinista y un lector sintético que consulta la ref fijada; no compara el producto completo en ese escenario.
