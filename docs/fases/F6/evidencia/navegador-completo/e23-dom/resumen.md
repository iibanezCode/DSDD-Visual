# e23-dom · E23/A14 (F6 S11)

**Comando**

```
cd /Users/igoribanez/Documents/Personal/DSDD-Visual
/usr/bin/time -p env PYTHONDONTWRITEBYTECODE=1 \
  python3 scripts/browser_check_f6b.py --scenario e23-dom --repeat 3 \
  --out docs/fases/F6/evidencia/navegador-completo/e23-dom
```

**Resultado:** `exit 0`. Tres repeticiones, 13/13 comprobaciones en cada una, `repetitions_identical: true`. Orca 1.4.290, runtime `ready`. Servidor real en `127.0.0.1` con puerto efímero; pestaña propia cerrada en `finally`.

## Expectativas (fijadas en el código antes de medir)

- Dos operaciones y dos avisos de tarjeta.
- Misma clase en las dos operaciones de zona y en los dos avisos.
- Estilos computados idénticos entre las dos operaciones, tanto en `summary` como en el cuerpo de la zona y en el aviso de tarjeta, para `opacity`, `color`, `filter`, `display`, `text-decoration` y `font-style`.
- El orden del DOM es el orden recibido, no un orden por edad.
- Ambas operaciones visibles, con cajas de texto no vacías.
- `opacity: 1` y `filter: none`.
- Sin marcas de obsoleto/atenuado por edad.
- Consola sin errores.

## Datos del escenario

Dos operaciones `kind: question`, mismo texto y mismo `read_at`, con `age_s_at_read` 18 000 s y 5 s. Se envían en orden **de más antigua a más reciente**. Cada una está vinculada a una tarjeta distinta mediante `task.operations`; así se mide el mismo contenido por la ruta de la zona «Requiere atención» y por la ruta del aviso de tarjeta.

Nota de método: en una ejecución de depuración previa las edades salieron `hace 0 s` porque el fixture usaba `age_s_at_read: 0`. Se corrigió el **fixture** (`age_s_at_read` = edad real) antes de la ejecución final; ninguna expectativa se cambió para adaptarla a la salida.

## Resultados medidos (idénticos en las tres repeticiones)

| Medida | Operación 5 h | Operación 5 s |
|---|---|---|
| Texto de la zona | `Pregunta pendiente · hace 5 h 0 min` | `Pregunta pendiente · hace 5 s` |
| Clase | `zone-item` | `zone-item` |
| `summary`: opacity / filter / display | `1` / `none` / `list-item` | `1` / `none` / `list-item` |
| `summary`: color / text-decoration / font-style | `rgb(240, 245, 250)` / `none` / `normal` | `rgb(240, 245, 250)` / `none` / `normal` |
| Cuerpo: opacity / filter / display | `1` / `none` / `block` | `1` / `none` / `block` |
| Aviso de tarjeta: clase | `warning aviso--question` | `warning aviso--question` |
| Aviso: opacity / filter / display | `1` / `none` / `block` | `1` / `none` / `block` |
| Visible / cajas de texto | sí / 1 | sí / 1 |

- Orden del DOM: `[5 h, 5 s]`, es decir, el orden recibido. No hay ordenación por edad.
- Marcas de obsoleto/atenuado encontradas: 0. El texto no contiene «obsolet», «atenuad», «antiguo» ni «anticuad».
- Consola: 0 errores.

## Qué NO cubre

- Solo se prueban dos edades (5 s y 5 h), no 1 min, 1 día ni cambios de edad entre sondeos.
- Solo `kind: question`; no `blocked`, `interrupted`, `running`, `role` ni la nota de D9 para `running` antigua.
- Solo las rutas de zona y aviso de tarjeta; no otras representaciones ni agrupaciones por proposal/repo.
- No se prueba `stale: true` ni una operación con `age_s_at_read` ausente.
- No se comparan tamaños de fuente, pesos ni colores de borde; el encargo pedía seis propiedades concretas.
- Solo tema oscuro activo; no claro.
- No se prueba la interacción con el reloj real durante varios minutos ni el refresco entre ciclos.

## Hallazgos

- **Ningún fallo de producto en este escenario.** Las dos edades reciben exactamente el mismo tratamiento visual y el mismo orden recibido; no se atenúan, agrupan, ocultan ni marcan por edad.
