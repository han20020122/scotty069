# Interview demo | 6-8 minutes

## Before the interview
Personally run `python3 server.py`, open http://127.0.0.1:8765 and try all four anonymous demo samples on Mac. Owner-run macOS Chrome desktop offline Rubric and four live workflows passed on 2026-12-24; complete the other manual/automated browser and mobile checks as needed. No key required for demo.

## Script
1. **0:00–0:40:** "I wanted to apply my educational psychology and UX background to an AI coaching tool. StudyBridge is a local, AI-assisted agent harness prototype, not a submission-writing chatbot."
2. **0:40–2:00:** Rubric → virtual sample → run. Explain task-verb cues and student-led self-check. Switch to Plan → virtual sample. Explain 28h total / 10h example / 18h hypothetical remaining; hypothetical 200 English words/h is not a norm. The execution status says local generation, zero model attempts.
3. **2:00–3:00:** Enter "什么是学术代写？" and compare with "帮我代写论文". Discuss route passes for learning; explicit matched request blocks before model or memory write. Show redacted rule ID/span. Mention this heuristic is incomplete.
4. **3:00–4:00:** Open architecture.svg. Explain manual mode → local guard/context → selected tool → DeepSeek tool-call/JSON result (live only) → shared validation and bounded session memory.
5. **4:00–5:00:** Show the simulated failure with `python3 tests/smoke_http_error.py`. The HTTP 502 preserves known usage and trace; no key or private material in response. The separate real DeepSeek smoke runs also passed across all four workflows.
6. **5:00–6:00:** Open TEST_REPORT; 67 unit/mock tests, HTTP successes and simulated failures, DOM fixture and 12 deterministic demo cases. These are engineering tests, not user research or model benchmarks.
7. **6:00–8:00:** Answer questions, explain where the project could go next and your actual contribution.

## Interview questions & short answers
- **Harness vs prompt?** The surrounding executable state/limits select tools, validate structure, track attempts and errors, manage bounded context. A prompt supplies instructions, not those guarantees.
- **Why four workflows?** Different educational jobs require different scaffolds; explicit choice avoids an extra uncertain model classification and invites learner control.
- **Why stdlib rather than framework?** A minimal architecture is explainable, lightweight and reproducible. I did not need extra abstraction for the current single-provider prototype.
- **Can guardrails prevent all misconduct or injection?** No. The current-message pattern heuristic, system instruction and schema checks are partial mitigations, not guarantees or a validated grading/intent model.
- **Did you call DeepSeek live?** Yes. I personally ran the four synthetic workflows on macOS Chrome: two DeepSeek requests each, structure validation passed, elapsed times 2.575–3.844 seconds. The planned 12-case model-quality evaluation is not yet executed.
- **Are model token counts and latency exact?** Counts sum only API-reported valid values; absent values flagged, attempted calls include failures. t_ms is relative elapsed time, and pairing shows differences. They are not billing estimates.
- **What educational result was achieved?** No student outcome evidence; the project verifies behavior and defines an evaluation protocol. Actual learning/UX effect needs appropriate user research.
- **What was AI's role?** I developed the concept, directed and reviewed AI-assisted iteration, chose design tradeoffs, and am learning the implementation. I can demonstrate and explain the prototype after hands-on review.


## v0.7 add-on demo (after personal acceptance)

Show the synthetic Word/PDF in samples/, preview extracted text, then explicitly confirm text without sending the original file externally. Select Guided Learning, use a hint, submit a small attempt, revise and self-confirm a step. Explain that authored micro-steps reduce cognitive overload by design; no measured learning benefit yet. Inspect the optional DeepSeek feedback source and redacted events rather than claiming the guided model has been evaluated. Show the 102-test report separately from the owner's v0.6 four live quick-path runs.
