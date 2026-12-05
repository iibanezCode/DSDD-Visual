# DSDD Visual

Visor local y de solo lectura. El código vive en `src/dsdd_visual`, las pruebas en `tests` y el contrato fijado en `contract`/`compat`. Ejecutar `PYTHONPATH=src python -m unittest discover -s tests -v`. No modificar repositorios o estado de DSDD desde el visor; servir solo en loopback y pintar texto con `textContent`.

Para las pruebas del modelo web se necesita Node.js; la aplicación en ejecución no lo requiere.
