# StudyBridge | A learning-experience × agent engineering case study

**Scotty · December 2026 · AI-assisted personal portfolio prototype**  
Educational psychology / UX research / applied AI

## Problem & product hypothesis
University learners may have difficulty turning assessment criteria into a workable plan, scoping a question, evaluating their argument and regulating their time. These are design hypotheses informed by my academic background and tutoring context, not results from user research on StudyBridge. A useful coach should help learners decide what to check rather than produce work for submission.

## Audience and four workflows

| Learner friction | Design response | Rationale |
|---|---|---|
| Unclear rubric verbs | Bloom-inspired task cues + self-check questions | External expectations can become self-assessment prompts; keyword cues are not a grade |
| Broad research topic | Five checks: object, context, evidence access, concept definition, task fit | Make an answerable question and access constraints explicit |
| Unclear argument | Claim, evidence and reasoning checks; reflect on counterarguments when relevant | Inspired by Toulmin argumentation; learner judges own draft |
| Unclear workload | Stage plan and transparent example time budget | Self-regulated learning: plan, monitor, reflect; 200 words/h is a hypothetical example, not a validated norm |

The decisions reference Krathwohl (2002), [revised Bloom taxonomy](https://doi.org/10.1207/s15430421tip4104_2); Zimmerman (2002), [self-regulated learning](https://doi.org/10.1207/s15430421tip4102_2); Cornell [rubric self-assessment](https://teaching.cornell.edu/teaching-resources/assessing-student-learning/using-rubrics); Purdue [Toulmin Argument](https://owl.purdue.edu/owl/general_writing/academic_writing/historical_perspectives_on_argumentation/toulmin_argument.html). These inform design, not evidence of learning outcomes.

## UX choices
- Four selectable tasks rather than one unstructured prompt; users keep control of their intended workflow.
- Show self-check prompts alongside actionable suggestions, not unverified judgments or grades.
- Show known time budget and uncertainty, not a promise that a schedule is feasible.
- Show returned execution events and error states; no fabricated progress while waiting and no hidden reasoning.
- Make legitimate academic-integrity discussion possible while redirecting locally matched explicit misconduct requests.

## Engineering choices and tradeoffs
![Architecture](architecture.svg)

- Code selects a single allowlisted local tool; model cannot supply arbitrary material/tool parameters. Manual mode simplifies testing, but does not automatically infer user intent.
- Offline deterministic rules and an injectable DeepSeek transport make protocol tests reproducible with no API spend. The real-key DeepSeek adapter was exercised successfully on all four synthetic workflow examples on the owner's Mac.
- Bounded memory and at most three model attempts prevent open-ended loops. No persistence or authentication, hence localhost only.
- Tiered keyword heuristic, scoped discussion/negation checks and category-specific responses; trace records IDs and positions, not matched text. Not semantic intent detection and not injection-proof.
- Exact JSON structure and size checks constrain output and can reject long legitimate results; no proof of correctness or integrity.
- Preserve trace and known token counts in failure responses for debugging; failed runs do not store learner summaries.

## Evidence
67 Python unit/mock-protocol tests passed in the Linux/Python 3.12 development environment. HTTP success and injected HTTP 502 integration, Node DOM fixture using real local-tool facts, and 12/12 synthetic demo fixtures passed. These establish the specified engineering behavior, not model quality, mobile visual correctness, student learning or usability. On 2026-12-24 the owner independently ran 67 tests and HTTP smoke on macOS/Python 3.15.3, verified the desktop Chrome offline Rubric and all four real DeepSeek workflows: two model requests each, passed structure validation, 2.575–3.844 seconds per successful run. Full browser automation, mobile visual checks and formal model/learner evaluation remain pending; project not publicly deployed.

## Reflection and next steps
1. Complete 390px/320px mobile visual acceptance and the optional automated browser suite on Mac.
2. Run the explicitly planned 12-case live reviewer evaluation separately from the completed four-workflow connection check.
3. If pursuing actual student research, define appropriate consent, privacy and relevant ethics review first. Do not claim improved grades based on software testing.

**My role:** Define the educational use case, choose and justify product requirements, direct AI-assisted iteration and review test evidence. Before presenting, personally run the demo, review the code and explain the architecture. Do not claim unaided implementation.


## v0.7 iteration: low-friction input and guided learning

User feedback after the first real Mac demo identified two pain points: documents should be importable without manually copying all text, and a learner who needs more support may be overwhelmed by a long list of suggestions. The v0.7 prototype introduces a local editable document preview and selectable guided vs quick-analysis paths. Guided learning splits each of the four workflows into four small tasks. Each task exposes why/what to do, an unrelated illustrative example, a small learner attempt, progressive hints, feedback and explicit self-confirmation before advancement. Backtracking and completion history support self-regulation. This is a designed scaffold, not validated personalization or a claim that students learned more.

Engineering acceptance: 102 automated tests in the development environment including real loopback HTTP; actual inline UI logic with the real local HTTP backend; 12 existing synthetic quick-analysis regression cases. Windows/macOS v0.7 visual interaction, live guided feedback and learner outcomes remain pending. A real-key v0.6 quick-path smoke report is historical and not a fresh v0.7 validation.


## v0.7.1 UX iteration: preventing stale task materials

During personal acceptance, the owner asked what happens if a learner selects a new PDF but skips manual preview/confirmation and proceeds. The old Word material could remain active, an avoidable mismatch between the UI's apparent state and the actual task. The owner selected automatic local preview; the implemented patch locks execution until the user confirms or cancels, shows the accepted document name, and prevents old guided progression after new material confirmation. The owner manually confirmed PDF automatic preview and use on Mac. This is a concrete formative usability finding and a single-user acceptance check, not a population-wide UX or learning-outcome evaluation.
