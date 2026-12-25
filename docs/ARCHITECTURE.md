# StudyBridge | Architecture & data flow

Local portfolio prototype · v0.7 · December 2026

![StudyBridge quick-analysis architecture (v0.6 core)](architecture.svg)

## v0.7 extensions

```text
File (.docx / text PDF) → POST /api/import (raw bytes) → bounded local extraction → editable browser preview → explicit confirmation of ≤6k chars
                                                                            ↓
Learning style: quick → existing Harness.run /api/run
                guided → /api/guide (start → hint/answer → self-confirm next → reflection/history)
                             └─ optional DeepSeek feedback on substantive answer only
```

GuideManager keeps up to 50 independent in-memory sessions, four authored steps and two hints per workflow. Substantive learner attempts must be submitted before explicit advancement; previous/back invalidates confirmation from that step forward. Feedback is a local cue-based self-check, not scoring. Real-provider feedback uses new bounded JSON contract (`feedback`, ≤320 characters), at most 1 attempted request per answer and 12 per guide, with explicit locally labeled feedback on failures, no silent switching. Current material and answer are untrusted; integrity checks run before provider. The UI shows the last action's redacted trace and cumulative known model usage.

Only the accepted selected text is sent into learning flow. The raw document itself is never sent externally. Imported document bytes are not retained; plaintext guide state is volatile and removable. Import uses octet-stream, same-origin check, 8 MiB, DOCX main XML, PDF 80-page and preview bounds; no OCR or macro execution.

## Three layers

| Layer | Responsibility |
|---|---|
| Browser UI (static/index.html) | Manual workflow selection, materials, learning scaffold, results, error states, operational trace and observed usage. Does not receive the API key. |
| HTTP server (server.py) | Localhost only, routes GET /api/config and POST /api/run, /api/reset, /api/import and /api/guide, checks Origin/content type/body size, translates errors to HTTP responses. Not a production auth system. |
| Harness (harness.py) | Bounded execution, integrity heuristic, tool registry, recent context, DeepSeek adapter, structure validation, error handling and trace. |

## Run sequence

1. Normalize input (nonempty string, ≤6,000 characters), resolve random hex session ID, read recent summaries.
2. Apply current-message integrity heuristic: explicit request → block before model or memory write; concept discussion → note and continue; ordinary request → continue.
3. Use caller-selected mode to bind exactly one of four tools. No automatic LLM routing.
4. **Demo:** run deterministic local tool → rule-based coaching result → common structure validation → memory and response. 0 model attempts.
5. **Live:** request #1 forces the selected tool; validate exactly one tool call, type, allowlist and empty arguments; perform only the locally bound read-only operation and transmit returned facts. Request #2 asks for coaching JSON. If output structure fails, allow one repair request (#3). No provider switching.
6. On success, validate final output and store a bounded summary + reflection question. On failure, return safe error with actual trace, known usage and session through HTTP 502. No memory write for a failed run.
7. UI renders scaffold, output, request pairing, time offsets and raw operational trace. This is batch reporting, not live streaming or model reasoning.

## Contracts

- DeepSeek model adapter supports .model and .complete(messages, tools, force, json_mode) and an injectable transport for protocol tests.
- Provider API URL: https://api.deepseek.com/chat/completions; default deepseek-flash; disabled thinking in tool calls. Owner verified four real-key workflow runs on macOS Chrome, 2026-12-24; see TEST_REPORT.md.
- Trace: stage, detail, status (ok/error/retry/guarded/note), and non-decreasing millisecond offset t_ms. Only completed observed events are shown; no raw reasoning, source material or key in trace.
- Usage: requests increments when a call is attempted, including failed calls; prompt/completion totals sum only returned nonnegative integers and are not estimated billing. Missing measurements flagged.
- Memory: most recently updated 50 sessions; at most 4 summaries per session, each summary/question limited to 200 chars, in memory only. Not user authentication or durable storage.
- Bounds: input 6,000 chars; JSON HTTP body ≤50,000 bytes, import request ≤8 MiB; output 3,400 chars total; 3 single-string fields ≤800 chars, list lengths 1–5, each item ≤500 chars. These limits are structural constraints, not semantic integrity or proof against injection.

## Key design tradeoffs

Manual routing is predictable and pedagogically transparent; not automatic agent planning. Explicit local heuristics are reproducible but may miss indirect requests or overblock contextual ones. The model supplies coaching text within a bounded path; a valid schema is not proof of educational quality. The local-only architecture is intentionally not production-ready.
