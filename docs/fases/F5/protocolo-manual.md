# Protocolo manual pendiente

No se ha realizado ninguna de estas comprobaciones. En una terminal local, con el fixture de F5 aún disponible, ejecutar:

```sh
export UV_CACHE_DIR=/private/tmp/dsdd-visual-f5/uv-cache UV_OFFLINE=1 XDG_CONFIG_HOME=/private/tmp/dsdd-visual-f5/config TMPDIR=/private/tmp/dsdd-visual-f5
/private/tmp/dsdd-visual-f5/bin/dsdd-visual --root /private/tmp/dsdd-visual-f5/e19-run/docs --dsdd /private/tmp/dsdd-visual-f5/dsdd-pin --state-dir /private/tmp/dsdd-visual-f5/e19-run/state --port 0
```

Abrir en Orca la URL que imprime, en un panel de al menos el 50 % de anchura. Registrar tamaño de ventana/panel, captura y resultado; cerrar con Ctrl-C al terminar. El arnés de F5 aún no expone los escenarios `mix` y `wide8`, por lo que este procedimiento usa E19 y no sustituye esas pruebas.

- [ ] Trackpad horizontal y vertical: desplazamiento efectivo y cabeceras visibles.
- [ ] Persistencia de la pestaña al cambiar de contexto.
- [ ] Apariencia y ergonomía, colores claros y oscuros.
- [ ] Zoom 200 % y ausencia de pérdida de contenido.
- [ ] Recorrido completo con teclado, foco visible y retorno al tablero.
- [ ] VoiceOver: nombres, tabla, orden y avisos comprensibles.
- [ ] Otros navegadores y producto real, cuando estén disponibles.
