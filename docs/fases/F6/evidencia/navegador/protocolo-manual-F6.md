# Comprobación manual pendiente

No se ha realizado. Con los fixtures temporales de F6 disponibles:

```sh
export DSDD_ROOT=/private/tmp/dsdd-visual-f6/dsdd-pin DSDD_STATE_DIR=/private/tmp/dsdd-visual-f6/e19-A/state DSDD_VISUAL_PORT=0
export UV_CACHE_DIR=/private/tmp/dsdd-visual-f6/uv-cache UV_OFFLINE=1 XDG_CONFIG_HOME=/private/tmp/dsdd-visual-f6/config TMPDIR=/private/tmp/dsdd-visual-f6
cd /private/tmp/dsdd-visual-f6/e19-A/docs
/private/tmp/dsdd-visual-f6/bin/dsdd-visual
```

Abrir en una pestaña de Orca la dirección mostrada. Anotar versión, pantalla, anchura del panel, pasos, resultado y captura. Detener con Ctrl-C.

- [ ] Panel real con anchura al menos del 50 %; desplazamiento con trackpad en ambos ejes.
- [ ] Persistencia de pestaña al cambiar de contexto.
- [ ] Apariencia clara y oscura y legibilidad al 200 %.
- [ ] Recorrido de teclado y foco visible; VoiceOver.
- [ ] Otros navegadores y producto real, cuando existan.
