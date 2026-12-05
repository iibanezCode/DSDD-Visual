# hostil-completo · A23/E27 (F6 S11)

**Comando**

```
cd /Users/igoribanez/Documents/Personal/DSDD-Visual
/usr/bin/time -p env PYTHONDONTWRITEBYTECODE=1 \
  python3 scripts/browser_check_f6b.py --scenario hostil-completo --repeat 3 \
  --out docs/fases/F6/evidencia/navegador-completo/hostil-completo
```

**Resultado:** `exit 0`. Tres repeticiones, 16/16 comprobaciones en cada una, `repetitions_identical: true`. Orca 1.4.290, runtime `ready`. Servidor real (`dsdd_visual.server.Server`) en `127.0.0.1` con puerto efímero; pestaña creada por el script y cerrada en `finally`. Sin red externa.

## Expectativas (fijadas en el código antes de medir)

- `window.__pwned` es `undefined`.
- `document.scripts.length` es 3 (los tres `script` de `index.html`).
- 0 elementos `img`, `iframe` o `a[href^=javascript]`.
- El texto literal `<script>alert(1)</script>` aparece como texto.
- `documentElement.scrollWidth == innerWidth` a 600 y 1400.
- `thead th` y `tbody th` tienen `position: sticky`.
- La desviación de cabecera/etiqueta respecto al borde del contenedor no supera el borde (D15, ≤ `clientTop`/`clientLeft`).
- Hay tarjetas y el tablero se desplaza en ambos ejes.
- La cadena hostil también llega a la ruta de aviso de pregunta (`kind: question`): al menos un aviso `.warning.aviso--question`.
- La consola no tiene errores.

## Inyección aplicada

Se mutó la vista fusionada de `f2-derived` con la misma cadena hostil en todos los campos de texto que la vista pinta: `product.name`, `product.repos`, ids/títulos/sprints de proposals, `task.title`, `task.repo`, `task.id`, `task.commit`, `task.sprint`, `depends_on`, `blockers[].ref/message/short`, `phases.current/completed/pending/ready/blocked_by`, `action.id/command/reason`, `error.message`, `phase_findings`, `findings[].id/summary/phase`, `operations[].id/kind/reason/short/line/subcommand`, `opening[].ref/title`, `harness.commit/version`, `report.markdown`, `status.notices[].message` y referencias de tareas/operaciones.

Cadena: `<script>alert(1)</script>`, `"><img src=x onerror=window.__pwned=1>`, `javascript:`, `</details><h1>`, U+202E, cuatro ceros anchos (U+FF10) y 200 000 caracteres `A`.

Además se duplicó la operación del fixture para cubrir la ruta de pregunta: la copia lleva `kind: question` y el mismo texto hostil, de modo que se mide también el aviso `.warning.aviso--question` de las tarjetas.

## Resultados medidos (idénticos en las tres repeticiones)

| Medida | 600 px | 1400 px | Esperado |
|---|---:|---:|---|
| `typeof window.__pwned` | `undefined` | `undefined` | `undefined` |
| `document.scripts.length` | 3 | 3 | 3 |
| `img,iframe,a[href^=javascript]` | 0 | 0 | 0 |
| Literal `<script>alert(1)</script>` | sí | sí | sí |
| `documentElement.scrollWidth` / `innerWidth` | 600 / 600 | 1400 / 1400 | iguales |
| `thead th` / `tbody th` | `sticky` / `sticky` | `sticky` / `sticky` | `sticky` |
| Desviación cabecera / etiqueta | 1 px / 1 px | 1 px / 1 px | ≤ borde (1 px) |
| Tarjetas | 8 | 8 | > 0 |
| Desplazamiento en ambos ejes | sí | sí | sí |
| Avisos `aviso--question` | 1 | 1 | > 0 |
| Errores de consola | 0 | 0 | 0 |

El marcador literal aparece en las seis regiones comprobadas: `#product-name`, `#harness-info`, `#banners`, `#zones`, `#board` y `#report`. U+202E **no** está en el DOM (lo elimina `safeText`); los ceros anchos sí aparecen. No hay desbordamiento horizontal del documento en ninguna de las dos anchuras.

## Qué NO cubre

- Producto sintético (`f2-derived`: 8 tareas, 2 proposals, 2 repos, 1 hallazgo, 2 operaciones —una de ellas `kind: question`—, 1 apertura). No es un producto real ni una matriz exhaustiva de tipos.
- La cadena de 200 000 caracteres no se pinta entera: `safeText` la recorta a 200/140/4000/30000 según el campo. Se comprueba el efecto (sin desbordamiento, sin ejecución), no el límite exacto de cada campo por separado.
- Solo se midió el tema oscuro activo (`prefers-color-scheme: dark`); no el claro.
- No se prueban zoom 200 %, trackpad, panel real, VoiceOver, otros navegadores, portapapeles ni impresión.
- `window.__pwned` indefinido no demuestra por sí solo que no se ejecutó ningún script sin asignación; se complementa con `scripts=3` y la ausencia de `img/iframe/javascript:`.
- El carácter U+202E se elimina antes de pintar; no se observa su efecto bidi porque no llega al DOM. Es una propiedad de `safeText`, no una prueba de neutralización visual de otra vía.

## Hallazgos

- **Ningún fallo de producto en este escenario.** Las 16 comprobaciones pasan en las tres repeticiones.
- Observación de alcance: la sanitización elimina U+202E; si en el futuro otro camino pintara texto sin `safeText`, esta prueba no lo cubriría.
