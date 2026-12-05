# a11y · accesibilidad básica (F6 S11)

**Comando**

```
cd /Users/igoribanez/Documents/Personal/DSDD-Visual
/usr/bin/time -p env PYTHONDONTWRITEBYTECODE=1 \
  python3 scripts/browser_check_f6b.py --scenario a11y --repeat 3 \
  --out docs/fases/F6/evidencia/navegador-completo/a11y
```

**Resultado:** `exit 0`. Tres repeticiones, 30/30 comprobaciones en cada una, `repetitions_identical: true`. Orca 1.4.290, runtime `ready`. Servidor real en `127.0.0.1` con puerto efímero; pestaña propia cerrada en `finally`. La medición se hizo en tema oscuro (`prefers-color-scheme: dark` = `true`).

## Expectativas (fijadas en el código antes de medir)

- Documento con `lang="es"`, un solo `h1` con texto «DSDD Visual».
- Landmarks: un `header[role=banner]`, un `main`, dos `section[aria-labelledby]`.
- `#board` con `role="region"`, `tabindex="0"` y nombre accesible.
- Nombres accesibles en botones, enlace de salto y regiones (árbol de accesibilidad de Orca).
- Sin `tabindex` positivo; primer foco en el enlace «Saltar al tablero» y segundo en «Actualizar ahora».
- `#live-status` con `aria-live="polite"` y `aria-atomic="true"`, con texto tras el render.
- `#connection` oculto al arrancar, con clase de error.
- Contraste calculado con valores computados: pill de estado ≥ 4,5:1 y texto principal ≥ 4,5:1.
- Regla `:focus-visible` con contorno ≥ 2 px, estilo `solid` y contraste ≥ 3:1.

## Resultados medidos (idénticos en las tres repeticiones)

| Comprobación | Medido |
|---|---|
| `document.documentElement.lang` | `es` |
| `h1` | 1, «DSDD Visual» |
| `header[role=banner]` / `main` | 1 / 1 |
| `#board` | `role=region`, `tabindex=0`, nombre «Tablero de tasks» |
| `section[aria-labelledby]` | 2 |
| Regiones con nombre | «Actividad del producto», «Resumen y atención», «Tablero de tareas», «Tablero de tasks» |
| Botones con nombre | «Actualizar ahora», «Copiar informe» |
| Enlace con nombre | «Saltar al tablero» → `#board` |
| `tabindex` positivos | 0 |
| Orden con Tab real | `skip-link` → `refresh` → `board` → `copy-report` |
| `#live-status` | `aria-live=polite`, `aria-atomic=true`, texto «Correcto» |
| `#connection` inicial | `hidden=true`, clase `banner banner--error` |
| Contraste pill «Correcto» | **10,69:1** |
| Contraste texto principal | **16,15:1** |
| Contraste texto secundario (informativo) | 11,27:1 |
| Regla `:focus-visible` | `3px solid var(--focus)`, color `#a9d2ff` |
| Contraste del color de foco | **9,41:1** |
| Errores de consola | 0 |

La pill de estado se midió en estado `ok` («Correcto»), con su color computado en tema oscuro y el primer fondo opaco ancestro (`.topbar`). El texto principal se midió con `color`/`background-color` computados de `body`.

## Qué NO cubre

- **Anillo de foco pintado:** la pestaña se ejecuta en segundo plano y `document.hasFocus()` es `false`, así que `:focus-visible` no se activa. Se verificó la **regla CSS** (3 px, `solid`, contraste 9,41:1) y el **orden de tabulación** con pulsaciones reales de Tab, pero no el anillo renderizado. Queda como límite declarado, no como fallo de la regla.
- VoiceOver, zoom 200 %, panel real de Orca, trackpad, apariencia clara y otros navegadores: no se simulan (fuera del alcance de este encargo).
- Solo se mide el tema oscuro; el claro no se activó en esta máquina.
- No se comprueba que los cambios de estado se anuncien **una sola vez** por transición ni que el reloj no genere spam; solo se verifica la configuración de la región viva y su texto.
- No se prueba el estado de conexión caída/recuperada: solo el estado inicial oculto y la configuración del banner. El arnés existente cubre esa transición visual, no su anuncio.
- No se valida el nombre accesible de todos los controles del tablero (resúmenes de `details`, tarjetas); el árbol de accesibilidad se consultó con `--interactive` y cubre botones, enlace, regiones y cabeceras.

## Hallazgos y observaciones

- **Ningún fallo en las 30 comprobaciones pedidas.** Los contrastes calculados superan 4,5:1 de forma holgada y la estructura de landmarks es la esperada.
- **Observación (baja) — el banner de conexión no es una región viva.** `#connection` (`src/dsdd_visual/static/index.html:26`) es un `<p>` con `hidden` y clase `banner banner--error`, sin `role="alert"` ni `aria-live`. `status.js` lo muestra al segundo fallo de `/api/snapshot`, pero su aparición no se anuncia por `#live-status` (esa región solo anuncia el estado global de `status.js`). No se declara fallo porque el encargo pedía comprobar «`aria-live`/estado de conexión», no la locución del banner; se deja registrado para la auditoría.
- **Límite de foco:** ver arriba; el anillo pintado no se pudo observar en una pestaña en segundo plano.
