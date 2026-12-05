# Coherencia

La instantánea declara exactamente `consistency: {"checked": false}`. Discovery, propuestas, releases, refs de task e integración, planes, findings, operaciones y borradores se leen sin fijarlos juntos; el proyecto no garantiza coherencia en F2. La nota de `phases.blocked_by: null` ante findings ilegibles es una extensión del contrato documentada para no presentar un desconocido como un objeto vacío. No se calcula `phases.ready`.
