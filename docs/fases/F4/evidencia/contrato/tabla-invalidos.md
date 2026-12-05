# Clasificación previa de ejemplos inválidos

La comprobación de ejecución rechaza versiones, colecciones, identidades, estados y tipos que usa la fusión. El validador del productor comprueba además sus invariantes internos. `tests/test_invalid_examples.py` enumera las 24 entradas y comprueba ambas expectativas.

- Ejecución: `bad-findings-status`, `bad-opening`, `bad-operation-links`, `bad-operations`, `bad-phase-findings`, `component-status`, `consistency-checked`, `duplicate-key`, `missing-consistency`, `missing-plan-status`, `missing-product`, `unsupported-version`.
- Solo productor: `blockers-array`, `consistency-count`, `consistency-stable-changed`, `consistency-unstable-empty`, `error-missing-scope`, `invariant-action`, `invariant-blockers`, `invariant-error`, `invariant-phases`, `phase-ready`, `unknown-blocker-kind`, `wrong-type`.

`phase-ready` contiene un booleano que el productor rechaza; el visor lo trata como desconocido para no deducir una lista. Un `kind` futuro desconocido se conserva como exige el detalle de F4. Los invariantes cruzados y el tipo escalar de duración permanecen a cargo del productor.
