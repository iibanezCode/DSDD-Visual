# DSDD Visual

Visor local y de solo lectura para instantáneas de DSDD. Requiere Python 3.11+, `uv` y un checkout compatible del harness; la versión experimental fijada se describe en `compat/dsdd.json`.

## Instalación desde cero

1. Instala Python 3.11+ y `uv` (<https://docs.astral.sh/uv/>, p. ej. `curl -LsSf https://astral.sh/uv/install.sh | sh`).
2. Clona el visor y el harness y deja el harness en el commit fijado en `compat/dsdd.json` (campo `sha`):

```sh
git clone git@github.com:iibanezCode/DSDD-Visual.git
git clone git@github.com:iibanezCode/dsdd-multirepo.git DSDD
git -C DSDD checkout "$(python3 -c 'import json;print(json.load(open("DSDD-Visual/compat/dsdd.json"))["sha"])')"
```

3. Instala el comando `dsdd-visual`:

```sh
uv tool install --editable ./DSDD-Visual
```

4. Arráncalo desde la raíz del producto (la carpeta del proyecto que usa DSDD y de la que se leen las instantáneas):

```sh
cd /ruta/al/producto
DSDD_ROOT=/ruta/a/DSDD dsdd-visual
```

El paquete no tiene dependencias de Python, así que no hay que crear un venv ni ejecutar `uv sync` para usarlo ni para las pruebas. Para las pruebas del modelo web hace falta además Node.js con `node --test` (18 o superior).

## Uso

```sh
uv tool install --editable /ruta/a/DSDD-Visual
cd /ruta/al/producto
DSDD_ROOT=/ruta/al/checkout/DSDD dsdd-visual
```

La aplicación imprime `http://127.0.0.1:8765/`. También acepta `--dsdd`, `--root`, `--state-dir`, `--interval` y `--port`; la configuración opcional es `$XDG_CONFIG_HOME/dsdd-visual/config.toml` (o `~/.config/dsdd-visual/config.toml`). No existe configuración de host. `DSDD_STATE_DIR` selecciona el estado de DSDD. Los flags tienen prioridad sobre el entorno y este sobre el fichero.

El visor no escribe en el producto ni en DSDD. Conserva en memoria el último dato válido cuando una lectura falla; `null` representa un desconocido y no una lista vacía. La página muestra el tablero de tasks (columnas por estado y filas por repo), las zonas de atención (operaciones, proposals en apertura, hallazgos globales, resumen de sprints y proposals con error de lectura), la barra de estado del ciclo con su edad, el botón «Actualizar ahora» y, cuando falla la lectura, un informe de diagnóstico copiable. Es una versión experimental: sus fases F2–F5 no están auditadas y solo se ha probado con un producto sintético (véase `docs/fases/F6/informe-aceptacion.md` para el estado de cada criterio y los hallazgos abiertos). La API y sus restricciones de acceso están descritas en `docs/api.md`.

Pruebas: `PYTHONPATH=src python -m unittest discover -s tests -v`. Las pruebas del servidor usan únicamente conexiones locales a `127.0.0.1`.

Para las pruebas del modelo web se necesita Node.js; la aplicación en ejecución no lo requiere.
