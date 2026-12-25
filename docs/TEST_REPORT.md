# Verification report — v0.7.1 (2026-12-25) + retained v0.6 evidence

## v0.7.1 usability iteration (2026-12-25)

After the owner manually imported a DOCX and verified real guided Rubric feedback in v0.7, the owner identified a risk of assuming selecting a file had already imported it. v0.7.1 automatically previews on file selection, shows current accepted material, locks execution and ongoing guide progression while import awaits confirmation or cancellation, and prevents advancing a stale guide when new material is confirmed. These paths passed the actual UI-script Node DOM fixture with real loopback HTTP; 102 Python tests still pass. The owner confirmed on macOS Chrome that selecting a PDF automatically displayed the preview and that confirmed material was shown and usable (2026-12-25 local time). Owner v0.7 Mac/Python 3.15.3 test run: 102 passed in 0.596s; screenshot also confirms 103-character DOCX import, progressive hint, local fallback after invalid API key, successful quick analysis after key correction and a genuine DeepSeek-guided feedback on the student's submitted answer. PDF auto-preview and use were confirmed by the owner after patching; full guided completion across four modes and mobile visual acceptance are not yet verified.

## v0.7 development acceptance

Linux / Python 3.12.16; pypdf 6.21.4; Node.js v24.24.0. No external API key used.

| Check | Result |
|---|---|
| Full Python unittest discovery | PASS — 102 tests (67 original + 15 document + 15 guided + 5 HTTP) |
| Document import | PASS — synthetic DOCX Unicode/tables; text PDF; scanned/empty/encrypted/corrupt, limits, dependency missing |
| Guided state machine | PASS — four workflows, progressive hints, explicit confirmation, back/reset, bounded sessions, mock real feedback and fallback, budget, guardrails |
| Real loopback HTTP integration | PASS — preview, cross-origin rejection, invalid input, mocked live guide feedback, no model calls on guard or hint |
| Existing HTTP and mock 502 smoke | PASS |
| Old DOM fixture | PASS |
| New inline UI + real loopback backend Node DOM fixture | PASS — file preview, 6000-character selection, guide hint/response/revision/next/back/reset/guard and quick path |
| Existing 12 synthetic demo cases | PASS — no API calls |
| v0.7.1 owner desktop browser | PASS (manual smoke): DOCX import and guided step in v0.7; PDF automatic preview and confirmed material use in v0.7.1. Full automated Chromium and mobile 390/320 checks not executed. |
| v0.7 live guided DeepSeek feedback | PASS (manual Rubric example, one submitted learner attempt): DeepSeek-labeled feedback identified the missing critical-analysis criterion. Other guided modes and full-session live QA pending. |
| v0.7 learning outcomes, formal model quality | NOT EVALUATED |

These checks verify structure and observable behavior, not educational impact. The following v0.6 table and owner-run real API results are preserved as historical evidence, not claimed as new v0.7 live runs.

## v0.6 retained evidence

| Check | Result |
|---|---|
| Python source compilation | PASS |
| Unit/mock-protocol tests (67) | PASS |
| Four demo workflows | PASS (unit tests) |
| Added boundary tests: guardrail variants, schema limits, capacity eviction, non-string input | PASS |
| Per-instance model configuration, demo tool error, allowlisted .env precedence | PASS |
| Integrity guard, allowlist, argument validation, length checks | PASS (unit tests) |
| Session memory bound and reset | PASS (unit tests) |
| DeepSeek request/response schema and repair budget | PASS with mocked responses only |
| Local server HTTP path, demo, trace, memory, reset, missing key | PASS |
| Frontend JavaScript syntax | PASS |
| Failure path, tool schema, timing, session normalization, malformed response, safe HTTP errors | PASS (mocked protocol/unit tests) |
| Actual HTTP 502 handler with injected mock provider, trace/usage/session, no input/key leakage or memory write | PASS |
| Frontend JavaScript success/error rendering and partial usage | PASS (Node DOM fixture, not visual browser test) |
| Bloom cues, answerability, argument self-check, daily time parsing, ambiguous quantities, repeatability | PASS (17 added unit tests) |
| Synthetic demo fixtures | PASS (12/12 structural/repeatability checks, zero live requests; not educational quality scoring) |
| Live-model quality evaluation protocol | DRAFT, NOT EXECUTED |
| Tiered integrity decisions, mixed/negative/quoted context, category response, redacted spans, no blocked memory write | PASS (14 added methods) |
| Four scaffold backend field contracts | PASS (4 added methods) |
| Real backend facts rendered through front-end DOM fixture, request pairing, elapsed duration, missing data, safe text, state/reset, demo vs live labels | PASS (fixture, not visual browser test) |
| Actual Chromium browser interaction | PASS — manual macOS Chrome desktop Rubric demo and four live workflow runs; full automated Chromium/mobile acceptance not executed |
| Live DeepSeek API request with a real key | PASS — 4/4 synthetic live workflows in macOS Chrome, deepseek-flash, two model requests per run |
| Accuracy against real assignment rubrics or students | NOT EVALUATED |
| Public production deployment | NOT DEPLOYED |

Live connection and structural validation are verified on four synthetic examples. These are engineering spot checks, not a model-quality or user-outcome benchmark.

Token totals include only nonnegative integer counts returned by the provider, not estimated billing. Failed/absent usage is flagged in trace. The 3400-character coaching-output cap is deliberate and may reject overly long otherwise valid responses; it is not a full academic-integrity guarantee.

## Reproduce and complete local acceptance
Development: Linux, Python 3.12.16. Owner acceptance: macOS, Python 3.15.3, Chrome, on 2026-12-24 (UTC+8); 67 tests passed in 0.011 seconds and the local HTTP smoke test returned PASS.

```bash
python3 -m unittest discover -s tests -v
python3 tests/smoke_http.py
python3 tests/smoke_http_error.py
node tests/smoke_frontend.js
python3 tests/evaluate_demo.py
```

See [release checklist](RELEASE_CHECKLIST.md) for remaining mobile and publication steps.

### Live API verification — owner-run, 2026-12-24

Model: deepseek-flash. All examples used synthetic materials in the same local browser session.

| Workflow / bound tool | Result | Requests | Input tokens | Output tokens | Elapsed | Prior summaries |
|---|---|---:|---:|---:|---:|---:|
| Rubric / rubric_check | PASS | 2 | 1226 | 436 | 2695 ms | 0 |
| Topic / topic_check | PASS | 2 | 1403 | 463 | 3844 ms | 1 |
| Feedback / draft_check | PASS | 2 | 1733 | 528 | 3276 ms | 2 |
| Plan / study_plan | PASS | 2 | 1995 | 418 | 2575 ms | 3 |
| Total (four successful runs) | 4/4 | 8 | 6357 | 1845 | 12390 ms | — |

The owner supplied screenshots of the rendered operational trace and returned usage for all four successful runs. Each trace showed the assigned tool passing permission/argument checks, model response structure validation, and session summary save, with no repair retry. Counts exclude earlier failed setup attempts. Elapsed time is observed end-to-end harness time, not a benchmark. Prior summaries increased from 0 to 3 across runs.

Setup troubleshooting: Python TLS certificate verification error resolved via the official macOS Python certificate installation; HTTP 401 resolved with a valid key; HTTP 402 resolved after the account had sufficient balance. Error states displayed without silently switching providers. No credentials are included.

Still outstanding: full browser automation and 390px/320px visual acceptance; the planned independent 12-case live quality review; learner outcomes; public deployment. The four live smoke runs are not completion of the 12-case evaluation.
