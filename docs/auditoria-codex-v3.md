# Auditoría independiente del plan DSDD-Visual v3

5 de diciembre de 2026. Alcance: lectura del plan v3, la auditoría OpenCode v2, código y pruebas del checkout DSDD identificado por el plan. No se ha implementado el producto, cambiado el plan ni modificado DSDD; no se ha ejecutado la suite ni una medición nueva. Las cifras del spike se citan como resultados documentados, no como medidas reproducidas en esta auditoría. Las referencias a líneas son relativas a los repositorios indicados.

## Dictamen

La arquitectura es viable como hipótesis de ingeniería, no como rendimiento o coherencia ya demostrados. La v3 corrige aspectos importantes de la v2: edad sin umbral, bloqueos desconocidos al fallar findings y confirmación de deliver genérica. Antes de implementar conviene resolver en el diseño los siguientes defectos, especialmente la huella de integración, la unidad de fusión y el contrato de fallo. No hay un defecto demostrado que obligue a cambiar los requisitos acordados.

## Hallazgos altos

### C-01. La huella puede omitir ramas de integración efectivamente leídas

**Comprobado.** El plan propone HEAD y refs `refs/heads/dsdd/*` y `refs/dsdd/*` (plan:171–173). DSDD resuelve la rama de integración configurada, no necesariamente HEAD ni una rama bajo `dsdd/`: `src/dsdd/workspace.py:19-20,120-121`; `tasks.py:43-55` y `proposals.py:357-365` leen esa rama. Una integración que avance con el checkout en otra rama puede cambiar etapa o hallazgos sin cambiar la huella propuesta.

**Impacto.** `stable=true` puede acompañar una mezcla de generaciones; el riesgo R4 no es necesariamente bajo. **Recomendación.** Capturar explícitamente nombre y SHA de cada rama de integración configurada, incluido docs, además de los refs de task, findings y snapshots; fijar esos SHA durante el intento cuando sea posible. Probar con barrera determinista que avanza una rama de integración distinta de HEAD y verificar reintento o inestabilidad. También cubrir registro de productos/ramas y creación, sustitución y borrado de archivos de estado relevantes. Comparar solo antes/después no detecta ABA ni toda escritura simultánea: documentar `stable` como ausencia de cambio observado, no atomicidad.

### C-02. El contrato parcial no define granularidad ni dependencias suficientes para fusionar

**Comprobado.** Hay un único `components.plans.ok` pero errores con alcance de task (plan:128–135); se conserva «por componente» (253–260), mientras una task debe actualizar etapa y otras mantener sus planes. Una lectura de findings fallida invalida bloqueos y también decisiones derivadas como `action`, totales de tarjetas bloqueadas y acreditación de hallazgos; `queries.py:79-88` condiciona acciones a los bloqueos. El ejemplo permite `action` junto a `blockers_incomplete` sin definir esta dependencia. `tasks` y sprints también comparten estados (`queries.py:21-42,56-64`).

**Impacto.** Un fallo de un plan puede congelar todos o borrar datos buenos; una acción o contador puede aparentar certeza con entradas incompletas, o una relación antigua puede atribuirse a una task nueva. **Recomendación.** Definir unidades de reemplazo por clave estable y alcance, estado `ok/error/unknown`, `read_at` y semántica de ausencia frente a eliminación; conservar únicamente datos anteriores del alcance fallido y marcar sus dependientes desconocidos. Si el ámbito o identidad de producto/proposal no es fiable, conservar la vista completa anterior. Fijar una matriz fuente→campos derivados y reglas de invalidación (incluidos sprints, fases, acción, hallazgos globales y contadores); `action=null`/desconocida cuando no se puedan evaluar sus precondiciones. Probar primer arranque sin datos previos, error localizado, recuperación, desaparición y cambio de identidad.

### C-03. Las excepciones actuales impiden asumir que el contrato parcial es automático

**Comprobado.** `status` calcula primero sprints, después bloqueos y finalmente findings (`queries.py:46-99`); `proposals.findings` lanza `Blocked` ante IDs históricos ambiguos (`proposals.py:367-371`), y `Store.operations` lee registros en un bucle sin aislamiento individual (`storage.py:151-168`). `cli.main` convierte errores a respuesta global (`cli.py:319-333`). El plan exige éxito parcial y etapa nueva con bloqueos desconocidos (plan:156–160, 253–260), pero no especifica dónde aislar errores ni diferenciar ausencia válida de lectura fallida.

**Impacto.** Reutilizar `status` directamente no cumple U12; un archivo malformado puede ocultar un conjunto entero. **Recomendación.** Implementar fronteras de error explícitas por fuente/alcance en snapshot, tipar error, alcance y reintentabilidad sin convertir errores de programación en datos vacíos; independizar etapas de findings y de las acciones dependientes. Inyectar fallos de Git, YAML/JSON, permisos, lectura interrumpida y ambigüedad, verificando el código de salida, JSON y comportamiento de fusión. No exigir equivalencia con `status` cuando este falla: exigirla para la intersección definida de resultados válidos y caracterizar sus errores por separado.

### C-04. Seguridad local: lectura sensible expuesta y opciones contradictorias

**Comprobado.** El plan permite `--host` (plan:267–269) y a la vez exige solo `127.0.0.1` (292–294). GET puede divulgar datos sensibles aunque no escriba; ausencia de CORS no impide toda petición entre orígenes, y Host/Origin deben cubrir también Origin ausente. El informe incluye rutas, comandos y stdout/stderr (263–265).

**Impacto.** Una escucha externa accidental o una validación permisiva puede exponer el estado. **Recomendación.** En el piloto fijar loopback y rechazar explícitamente hosts externos, validar Host con puerto y Origin cuando exista, y proteger la lectura entre orígenes mediante política de solicitudes/navegador apropiada; sin asumir que CORS es autenticación. Limitar tamaño/tiempo de subprocess y respuesta, escapar informes, desactivar listado de directorios y redirigir recursos solo a rutas previstas. Probar Host malicioso, Origin cruzado y ausente, métodos distintos de GET, XSS y binding; documentar que procesos locales del mismo usuario pueden leer el servicio y que informes pueden contener secretos. Botón de reintento: definirlo sin violar GET/solo lectura, por ejemplo acción local de refresco del cliente sin mutación del producto.

## Hallazgos medios

### C-05. Rendimiento aún no demostrado y p95 insuficientemente operacionalizado

**Comprobado.** El plan reconoce que el spike no incluye `implementing`, mide optimizaciones en proceso sin equivalencia y solo una máquina/caché caliente (plan:57–88). E19 introduce 3–4 en ejecución (327), y A17 prevé ≥30 ciclos en ≥2 sesiones y p95 objetivo condicionado (448–449). Esto respeta U15, pero no especifica si son 30 por sesión o en total, estimador de percentil, tratamiento de timeouts/errores ni qué constituye publicación. Dos sesiones de 30 muestras dan un estimador de cola todavía incierto; no justifican garantía general.

**Impacto.** Distintas implementaciones pueden dar cifras incompatibles o excluir ciclos lentos y declarar éxito espurio. **Recomendación.** Registrar todos los intentos consecutivos, ≥30 por sesión, p95 nearest-rank `ceil(0,95*n)` por sesión y combinado, máximo, fallos/timeouts y denominador; no descartar fallos silenciosamente. Medir con reloj monotónico desde lanzamiento hasta publicación accesible del estado fusionado, distinguir duración de ciclo, intervalo y edad observable. Fijar fixture reproducible con 2 proposals, 40 tasks, 3–4 `implementing`, mezcla E19, cantidades de repos, dependencias, refs y hallazgos; guardar generador, commits, máquina, carga y resultados crudos. Medir además por separado contención/reintentos, caché fría y 2×50 sin convertirlos en requisito. Si falla el objetivo, presentar p95 y frescura real y explicar viabilidad, sin declarar que el objetivo se cumplió. Los 3,6–4,4 s y 0,6 s son indicios exploratorios, no previsión garantizada.

### C-06. Versión y compatibilidad del esquema incompletas

**Comprobado.** El esquema es un esbozo (plan:119–153), el visor rechaza versiones no soportadas (106–109) y el contrato dice que cada fuente ausente produce null y error (156–158), pero no define campos obligatorios, tipos, unicidad, compatibilidad de campos extra, límites, identificación estable de scopes o errores de validación. `commit` y `local_changes` no identifican por sí solos el contenido de cambios sin commitear.

**Impacto.** El mismo número de versión puede aceptar formatos incompatibles y una instalación modificada puede reproducirse mal. **Recomendación.** Fijar en F1 esquema versionado ejecutable y reglas de evolución, claves obligatorias/opcionales y nullable, códigos y scope, timestamps, orden y rechazo de duplicados, límites, salida parcial/global y unknown fields. Rechazar versión no compatible antes de fusionar y conservar vista anterior. Registrar SHA, versión y estado dirty; en medición, identificar también el diff o usar checkout limpio. Añadir ejemplos válidos/parciales e inválidos y prueba de compatibilidad hacia delante/atrás según la política elegida, sin duplicar la misma validación en tres capas.

### C-07. Concurrencia, caché y plazo no tienen invariantes completos

**Comprobado.** El plan permite deduplicar Git por intento y hasta 8 procesos (175–181), N=3 (171–173) y timeout de ciclo de al menos 30 s (247–249). `GIT_OPTIONAL_LOCKS=0` ya figura en `git.py:16-20`; no convierte varias lecturas en transacción ni prueba equivalencia. E24 dice «inestable → reintento → parcial» (332), mientras §5.3 indica emitir `stable=false`, no necesariamente parcial.

**Impacto.** Caché entre intentos o consultas por ref móvil puede perpetuar resultados antiguos; subprocess o hijos pueden sobrevivir al timeout. **Recomendación.** Caché solo dentro del intento y claves que incluyan repo, argumentos, entrada y SHA fijado; invalidar completamente al reintentar. Limitar concurrencia y presupuesto total, cancelar y recoger procesos hijos, publicar una única generación sin solapamientos, y especificar qué ocurre si se agota el plazo antes de producir JSON. Separar tests de cambio detectado, agotamiento estable=false y error parcial; no exigir que inestabilidad implique parcialidad. Verificar que la vista no oculta antigüedad ni interpreta stable=false como coherencia garantizada.

### C-08. Suite y pruebas de interfaz necesitan separación operativa

**Comprobado.** §5.5 exige la suite existente solo para optimización de status (plan:189); §11 enumera pruebas nuevas sin distinguir responsables y comandos (337); F1 menciona tests (363). La suite real usa `unittest` y README prescribe `PYTHONPATH=src python -m unittest discover -s tests -v` (`DSDD/README.md:24-27`; por ejemplo `tests/test_workflow.py:1-9`). A24 deja toda la vista como checklist manual (plan:461–463), aunque §11 menciona DOM y capturas.

**Impacto.** Podría omitirse la regresión del harness al añadir snapshot o depender solo de capturas manuales. **Recomendación.** Establecer tres grupos con comandos y resultados separados: (1) ejecutar suite existente completa del harness para cualquier cambio DSDD, con fixtures aislados; (2) añadir en DSDD pruebas de snapshot y, solo si se optimiza, caracterización de status antes/después, incluyendo errores y no escritura; (3) suite propia del visor para validación, fusión, servicio y navegador. Automatizar en navegador común DOM/accesibilidad básica, texto hostil, estados parciales, actualización, scroll horizontal y vertical, cabeceras, viewport 600/900/1400 y comprobaciones geométricas; capturas como evidencia de regresión, no único oráculo. Automatizar apertura/navegación en Orca si su API soporta reproduciblemente el entorno; si no, documentar por qué y hacer manual S1/A24 con versión, ancho real ≥50%, pasos, scroll con trackpad y captura. El aspecto y ergonomía finales requieren revisión humana. Una sola prueba extremo a extremo con fixture real cubre conexión de capas; reservar casos combinatorios a la capa que los posee, evitando repetirlos todos en navegador.

### C-09. Alcance y estimación no son todavía un compromiso verificable

**Comprobado.** F0–F4 suman 11,5–24 jornadas (plan:360–369), más optimización opcional. F1 incluye análisis estructurado, fuentes, equivalencia, errores y concurrencia; F4 incluye instalación, benchmark y auditoría en 1–2 jornadas. No hay datos de velocidad del equipo ni implementación terminada para respaldar precisión. El plan simultáneamente fija columnas (45, 198–200) y permite sobrescribirlas (267–269).

**Impacto.** El extremo inferior puede omitir integración, estabilización de tests y repetición de medidas; configuración de columnas puede ampliar alcance y contradecir acuerdo. **Recomendación.** Mantener rango como hipótesis de baja confianza, registrar tiempos por fase y reestimar tras F0 y un corte vertical F1/F2; presupuestar explícitamente harness existente, automatización de navegador, validación Orca y correcciones. Mantener columnas fijas en piloto y retirar la sobrescritura salvo cambio de requisito. Revisar también coherencia de «solo GET» con botón de reintento y el enunciado de E24.

## Contraste de decisiones y evidencia

- **Esperas y motivos:** U7/U16, §6.4 y A14 (plan:34, 43, 219–221, 443–444) respetan edad sin umbral ni clasificación; no adoptar la propuesta de 12 h de la auditoría anterior. Motivos breves se prevén, con texto completo desplegable; evitar que los datos completos aparezcan por defecto.
- **Web local e instalación nativa:** U3 y §§8–9 (plan:30, 273–288) están decididas; Orca es un gate de viabilidad, no una reapertura de interfaz o Docker.
- **Escenario representativo:** U2/U15 y E19 fijan 2 proposals, 40 tasks y 3–4 en ejecución (plan:29, 42, 327). La mezcla anterior del spike no lo cumple; no extrapolar como aceptación.
- **Datos parciales:** U12 y A20 (plan:39, 454) exigen etapa actual y bloqueos desconocidos si falla findings, o etapa anterior con edad si falla tasks. C-02 y C-03 indican trabajo de diseño para cumplirlo, no una decisión pendiente del usuario.
- **Auditoría anterior:** consultada `docs/auditoria-opencode-v2.md`, en particular B-01/B-02 y B-07–B-12. La v3 integra las decisiones U12–U16; la recomendación histórica de clasificar esperas por 12 h ya fue rechazada. La presencia del código mencionado arriba está comprobada; la equivalencia del futuro snapshot y los resultados de aceptación siguen siendo hipótesis.

## Decisiones realmente pendientes

La decisión de iniciar implementación y aprobar el plan de cambios de DSDD sigue pendiente según P1 (plan:471–477). Elegir si se dispone de un producto real válido para validación adicional es una cuestión práctica abierta; el fixture representativo acordado sigue siendo el criterio base. Las opciones de subcomando, detalle de esquema, herramienta de navegador, formato de percentil y tratamiento técnico de caché son decisiones de ingeniería resolubles dentro del alcance, no preguntas que deban bloquear al usuario. El indicador de agentes queda fuera del piloto salvo que la investigación acotada aporte asociación fiable y se decida ampliar alcance. La actualización de archivos personales fuera del proyecto requiere su autorización específica si se pretende realizar; no es necesaria para esta auditoría.
