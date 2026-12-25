"""Deterministic fixture regression, not an assessment of model quality or student learning."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from harness import Harness,validate_result
cases=json.loads((Path(__file__).resolve().parents[1]/"evaluations/synthetic_cases.json").read_text())
for c in cases:
    a=Harness().run(c["mode"],c["text"]);b=Harness().run(c["mode"],c["text"])
    assert a.provider==b.provider=="demo" and a.usage["requests"]==b.usage["requests"]==0
    assert a.facts==b.facts and a.result==b.result
    validate_result(a.result)
    print(c["id"],c["mode"],"PASS (deterministic schema and repeatability)")
print(f"PASS: {len(cases)}/{len(cases)} synthetic demo cases, zero live API requests. Human review expectations not scored.")
