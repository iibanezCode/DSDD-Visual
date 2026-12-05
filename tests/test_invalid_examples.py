import json,unittest
from pathlib import Path
from dsdd_visual.contract import ContractError,validate
from support.contract_validator import validate as validate_producer
ROOT=Path(__file__).resolve().parents[1]
# F4 checks version, top-level containers, statuses, identity and fields needed for merging.
RUNTIME={'bad-findings-status','bad-opening','bad-operation-links','bad-operations','bad-phase-findings','component-status','consistency-checked','duplicate-key','missing-consistency','missing-plan-status','missing-product','unsupported-version'}
PRODUCER={'blockers-array','consistency-count','consistency-stable-changed','consistency-unstable-empty','error-missing-scope','invariant-action','invariant-blockers','invariant-error','invariant-phases','phase-ready','unknown-blocker-kind','wrong-type'}
class InvalidExamples(unittest.TestCase):
 def test_each_example_has_prior_classification(self):
  schema=json.loads((ROOT/'contract/schema.json').read_text());paths=list((ROOT/'contract/examples/invalid').glob('*.json'));self.assertEqual({p.stem for p in paths},RUNTIME|PRODUCER)
  for path in paths:
   data=json.loads(path.read_text())
   with self.subTest(path=path.name):
    with self.assertRaises(ValueError):validate_producer(data,schema)
    if path.stem in RUNTIME:
     with self.assertRaises(ContractError):validate(data)
    else:validate(data)
