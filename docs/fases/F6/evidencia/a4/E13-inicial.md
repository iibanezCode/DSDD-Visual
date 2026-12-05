# Diagnóstico de DSDD Visual
Se intentó leer una instantánea en modo de solo lectura.
- Carpeta: /private/tmp/dsdd-visual-f6/a4
- Raíz solicitada: None
- Harness: /private/tmp/dsdd-visual-f6/dsdd-pin
- Estado: /private/tmp/dsdd-visual-f6/a4/multiple-state
- Visor: 0.1.0
- Python: 3.15.2
- Commit del harness: d598d18aa522a1152371d7b8d2ac8b72c1ed3383
- uv: uv 0.13.8 (Homebrew 2026-11-12 aarch64-apple-darwin)
- DSDD_ROOT: /private/tmp/dsdd-visual-f6/dsdd-pin
- Candidatos locales: /private/tmp/dsdd-visual-f6/a4/invalid/product.yaml
- Código: harness-failed; salida: 3
## Comando
```
uv run --script /private/tmp/dsdd-visual-f6/dsdd-pin/scripts/workflow.py --state-dir /private/tmp/dsdd-visual-f6/a4/multiple-state --json snapshot --budget 24
```
## Salida
```
{
  "error": "Cannot discover a DSDD product. Use --root or run setup.",
  "exit_code": 3
}

```
## Error
```

```
Comprueba la ruta del harness, el producto y la configuración antes de volver a intentarlo.
