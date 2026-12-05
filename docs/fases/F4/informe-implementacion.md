# Implementación F4

F4 está implementada **sin auditoría independiente**, sobre F2 y F3 también no auditadas. El contrato se copió del commit DSDD `d598d18aa522a1152371d7b8d2ac8b72c1ed3383`; `compat/dsdd.json` registra `cierre: null` y `auditado: false`. La worktree DSDD permanece limpia y en el mismo SHA. No se hicieron commits en DSDD-Visual ni se modificaron las otras worktrees.

El nuevo paquete `dsdd_visual` localiza el harness, ejecuta `snapshot` con un plazo externo y salida limitada, valida antes de fusionar, conserva datos por unidad, ofrece un ciclo sin solapamiento y sirve una página mínima y API en `127.0.0.1`. El contrato de la API está en `docs/api.md`; el detalle de campos desconocidos pasa a [F5](hallazgos-para-F5.md). El servidor limita Host y Origin, no habilita CORS y presenta el informe como texto. No existe aún el tablero de F5.

En un entorno limpio con instalación editable sin red, la suite pasó **29 pruebas, 0 fallos/errores/saltos** ([G3](evidencia/g3/run-entrega.txt)); los grupos de proceso, ciclo y servidor pasaron tres repeticiones ([1](evidencia/g3/entrega-1.txt), [2](evidencia/g3/entrega-2.txt), [3](evidencia/g3/entrega-3.txt)). La instalación con `uv tool install --offline --editable` usó directorios de herramientas temporales y una copia de la caché de `uv`, sin descargas ([instalación](evidencia/instalacion/install.txt)). El sandbox normal no permitió abrir sockets locales; las pruebas de loopback se ejecutaron con el mecanismo de permisos del entorno.

El [recorrido final](evidencia/e2e/resultado-definitivo.txt) arrancó el ejecutable instalado sin argumentos en un producto sintético, comprobó cuatro tasks y una proposal, confirmó el SHA del harness desde la API y observó `pending → planning` después de mover una ref del fixture. Cuatro ciclos medidos no cambiaron los 95 archivos del fixture antes de la mutación, y el proceso terminó con SIGTERM. Los informes de arranque para producto ausente, manifiesto inválido y dos productos devolvieron 3, 2 y 3 respectivamente ([informes](evidencia/informes/)).

| Criterio | Resultado | Evidencia y límites |
| --- | --- | --- |
| F4-A1 | Cumple | 29 pruebas en entorno limpio, tres repeticiones de los grupos de procesos, ciclo y servidor; IDs en `evidencia/g3/ids.txt`. |
| F4-A2 | No verificado íntegramente | Se prueban etapa, proposal y colecciones fallidas, recuperación parcial y desconocidos; no se han probado todas las combinaciones M0–M10 ni hashes de unidades ajenas en cada caso. |
| F4-A3 | Cumple | Rechazo de versión antes de fusionar, duplicados por colección y [tabla de inválidos](evidencia/contrato/tabla-invalidos.md); se conserva la vista ante fallos de ciclo. |
| F4-A4 | No verificado íntegramente | Se prueban no solape, backoff, refresco, límite de salida y plazo con un nieto; faltan un cliente que no lee stdin, SIGTERM durante un ciclo y todas las combinaciones de reloj. |
| F4-A5 | No verificado íntegramente | Se prueban loopback, Host, Origin, rutas, métodos y cabeceras; no se ha caracterizado un cliente lento o cabecera enorme. La página no contiene APIs de inserción HTML. |
| F4-A6 | No verificado íntegramente | Hay informes de E13/E14/E15, acotado y vallas seguras; no se ha probado que el servicio siga activo tras cada fallo posterior a la identificación. |
| F4-A7 | Cumple | Producto sintético real, estados y SHA desde API, cambio reflejado y 95 archivos iguales durante lecturas; no se usa un producto real del usuario. |
| F4-A8 | Cumple | Instalación editable offline en directorios temporales, ejecución sin argumentos y apagado en E2E. |
| F4-A9 | Cumple | [35 blobs del pin](evidencia/contrato/sync.txt) coinciden; `compat` declara ausencia de cierre y auditoría. |
| F4-A10 | No verificado íntegramente | [Huellas](evidencia/entorno/comparacion.txt) coinciden en contenido de estado/caché, docs/fixtures previos y cambios DSDD-2; los sin seguimiento de main se contrastaron con el hash final de F3 inmediatamente anterior, no con uno nuevo en S0 de F4. |
| F4-A11 | Cumple | Informes, código y manifiesto presentes; F2/F3/F4 se declaran no auditadas y no se han creado commits. |

Se preservan las limitaciones heredadas: `stable` no garantiza atomicidad ni detecta ABA; `blocked_by: null` y `phases.ready` desconocido no se convierten en vacío; un finding ambiguo no causa bucles de reintento. El caso real S4, el protocolo manual de S1 y la integración en main siguen pendientes del usuario. Los efectos fuera del repo se limitan a `/private/tmp/dsdd-visual-f4`, incluidos la instalación, la copia de caché y los fixtures.
