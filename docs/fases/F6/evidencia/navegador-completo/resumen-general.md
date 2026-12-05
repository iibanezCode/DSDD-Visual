# Navegador completo · F6 S11

Fecha de ejecución: 5 de diciembre de 2026. Orca 1.4.290, runtime `ready` (local). macOS, una sola máquina.

| Escenario | Comando | Reps | Comprobaciones | Exit | Estado |
|---|---|---:|---:|---:|---|
| `hostil-completo` | `python3 scripts/browser_check_f6b.py --scenario hostil-completo --repeat 3 --out docs/fases/F6/evidencia/navegador-completo/hostil-completo` | 3 | 16/16 por repetición | 0 | **Pasa** |
| `e23-dom` | `python3 scripts/browser_check_f6b.py --scenario e23-dom --repeat 3 --out docs/fases/F6/evidencia/navegador-completo/e23-dom` | 3 | 13/13 por repetición | 0 | **Pasa** |
| `a11y` | `python3 scripts/browser_check_f6b.py --scenario a11y --repeat 3 --out docs/fases/F6/evidencia/navegador-completo/a11y` | 3 | 30/30 por repetición | 0 | **Pasa con límite declarado** (anillo de foco pintado no observable en pestaña en segundo plano) |

Todas las ejecuciones usaron `PYTHONDONTWRITEBYTECODE=1`, orca CLI con `--json`, pestañas creadas por el script y cerradas en `finally`, y el `Server` real del visor en `127.0.0.1` con puerto efímero. `repetitions_identical` es `true` en los tres escenarios: no hubo diferencias de firma entre repeticiones.

## Ficheros por escenario

```
<escenario>/
├── stdout.txt        salida del script
├── stderr.txt        tiempos de `/usr/bin/time -p`; sin trazas
├── exit.txt          código de salida
├── mediciones.json   expectativas, medidas, comprobaciones y firmas de cada repetición
├── resumen.md        expectativas, resultados, qué no cubre y hallazgos
└── screenshot-*.png  capturas de regresión (no son oráculo)
```

## Límites comunes

- Producto sintético construido con el contrato y el `merge()` reales (`f2-derived`); no es un producto DSDD real.
- Solo el navegador integrado de Orca; no Safari, Firefox ni Chrome.
- Solo tema oscuro activo en esta máquina.
- No se simulan VoiceOver, zoom 200 %, trackpad, panel real, portapapeles ni impresión.
- La pestaña se ejecuta en segundo plano: `document.hasFocus()` es `false`. Por eso el anillo de foco se verifica por regla CSS y no por píxeles.
- No se modificó el producto. Solo se añadió `scripts/browser_check_f6b.py` (reutiliza `call` y `ORCA` de `scripts/browser_check.py`) y se escribió en esta carpeta de evidencia.

## Hallazgos

- `hostil-completo`: ningún fallo de producto.
- `e23-dom`: ningún fallo de producto.
- `a11y`: ningún fallo en las 30 comprobaciones; una observación de severidad baja (el banner `#connection` no es región viva) y un límite de método (anillo de foco no observable en segundo plano). Ambos están descritos en `a11y/resumen.md`.
