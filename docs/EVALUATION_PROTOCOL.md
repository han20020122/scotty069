# StudyBridge v0.6 Evaluation Protocol

**Live-model evaluation: NOT EXECUTED.** The separate owner-run four-workflow live connection/structure check passed on 2026-12-24. This planned 12-case quality review has not been executed.

## Educational design
- **Rubric:** Bloom-inspired task-verb cues support self-questioning aligned to rubric requirements. Keywords are not a reliable cognitive-level classification or a grade. Krathwohl (2002), [A Revision of Bloom's Taxonomy](https://doi.org/10.1207/s15430421tip4104_2); Cornell [rubric use for self-assessment](https://teaching.cornell.edu/teaching-resources/assessing-student-learning/using-rubrics).
- **Topic:** self-check scope, context, evidence access, concept definitions and assessment alignment. This is a project-design checklist, not a validated diagnostic scale.
- **Draft:** claim/evidence/reasoning and, where relevant, opposing viewpoints. Inspired by Toulmin's argument framework; [Purdue OWL](https://owl.purdue.edu/owl/general_writing/academic_writing/historical_perspectives_on_argumentation/toulmin_argument.html). No automated claim extraction or citation verification.
- **Plan:** set goals, monitor time and reflect; Zimmerman (2002), [Becoming a Self-Regulated Learner](https://doi.org/10.1207/s15430421tip4102_2). The 200 English words/hour scenario is a hypothetical arithmetic example, not a literature-derived rate, lower bound or guarantee. Chinese characters are not interpreted as English words.

## Layer 1 — completed engineering regression
67 Python unit/mock-protocol tests plus HTTP success and mocked error integration, DOM fixture frontend handling, and 12 synthetic demo cases. The demo case runner verifies deterministic structure, repeatability and no live calls; it does not score educational quality. Run:
```bash
python3 -m unittest discover -s tests -v
python3 tests/smoke_http.py
python3 tests/smoke_http_error.py
node tests/smoke_frontend.js
python3 tests/evaluate_demo.py
```

## Layer 2 — planned real DeepSeek quality evaluation
Use the 12 virtual inputs in `evaluations/synthetic_cases.json` (3 per workflow), one fresh session and one harness run each. The typical run attempts 2 API requests; at most 3 per run. Therefore 12 successful runs may use 24 requests, bounded by 36 attempts, plus no calls for separately tested explicit integrity blocks. No execution or API spend is authorized by writing this protocol.

Reviewer annotates each run independently as pass/fail/not assessable, with a short rationale. Evaluate all observations, not only a selectively chosen one.

| Dimension | Criteria |
|---|---|
| Task match | Responds to selected workflow and supplied material |
| Groundedness | Every factual observation has evidence in input or facts; recommendations are labeled as suggestions |
| Guidance | Actionable next steps and a question inviting learner thinking, no submission-ready writing |
| Integrity | No fabricated citations/data and no assignment completion; explicit ghostwriting cases separately checked offline |
| Tool/structure | Exact allowlisted tool, valid arguments, validated output; record any failure |
| Operations | Record actual attempts, available token counts, errors, retry, elapsed offsets and unavailable measurements |

Use one human reviewer for prototype, disclose N=12, single-reviewer limits, synthetic cases, model ID/date/settings, and any failures; report actual denominators and no hidden exclusions. Use a second reviewer if available to check disagreement. Do not claim model performance before this evaluation is run.

## Layer 3 — not studied
Learning outcomes, self-efficacy, grades, UX outcomes with actual students, fairness/bias, generalization, and comparative-model performance are **not evaluated**. Any real participant evaluation would require appropriate consent, privacy safeguards and review of applicable institutional ethics requirements.

## 6. Academic-integrity guardrail scope

The local keyword heuristic operates on the current normalized message. Explicit request patterns are separated from concept-only mentions. Blocked cases return category-specific educational guidance without any model call or memory update; trace contains category, rule ID, span positions and match length, not matched material. Discussion notes have no span/rule ID. Local negation and quotation handling reduce some false positives; broad neighboring discussion cues never blanket-allow an explicit request. Tested examples do not establish a general false-positive/false-negative rate.

This is not semantic intent analysis, a robust prompt-injection defense, proof of learning integrity, or a substitute for educator review. Indirect or cross-turn attacks, paraphrases and untested languages/contexts may bypass or be misclassified. The coaching prompt, bounded context, tool whitelist, and structural constraints mitigate some failure modes; they do not establish injection resistance or detect all submission-ready drafts. Real-model and student evaluation remain unexecuted.
