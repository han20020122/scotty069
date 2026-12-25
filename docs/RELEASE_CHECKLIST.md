# Release checklist | macOS and GitHub

This package is ready for **local review**. No GitHub repository has been created or published. Public sharing requires your decision.

## A. Local acceptance
1. Unzip archive. In Terminal: `cd ~/Downloads/StudyBridge` (adjust to actual path).
2. Run:

```bash
python3 --version
python3 -m unittest discover -s tests -v
python3 tests/smoke_http.py
python3 tests/smoke_http_error.py
node tests/smoke_frontend.js  # optional Node.js logic fixture
python3 tests/evaluate_demo.py
python3 server.py
```

Run 4 demos in Safari/Chrome at http://127.0.0.1:8765 and test integrity, error states and reset. Check 390px and 320px via responsive design controls. Record actual results in TEST_REPORT.md. Terminal Ctrl+C stops service. Optional Playwright script: install requirements-dev.txt, then `python3 -m playwright install chromium` and run `python3 tests/smoke_browser.py`. Owner-run desktop Chrome Rubric demo and four live workflows passed on 2026-12-24; remaining browser automation and 390px/320px visual acceptance are pending.

## B. Real API verification (four-workflow connection check completed 2026-12-24)
Create Key at https://platform.deepseek.com/ and check billing. Use hidden input `python3 server.py --deepseek`; never paste the key into chat, shell history, public screenshots, README or Git. Use a virtual example with the live selector. If successful, separately record the model ID/date, actual usage, result validation and trace. A single connection test is not a quality evaluation. The planned 12 synthetic live runs can cost up to 36 attempted requests. Review usage/pricing before running. Do not deliberately use a wrong key or incur unnecessary calls just to simulate errors; existing mock tests cover failure. Update reports from actual evidence only.

## C. Privacy / attribution review
- Review docs/code for private names, materials, credentials; use only synthetic cases.
- Check .gitignore: .env and .env.* excluded, !.env.example exception. Do not commit .env, key files or private screenshots.
- Ensure resume and GitHub README do not claim actual deployment, unverified model-quality results, unaided implementation or student outcomes.
- Choose license only if owner wants permission for redistribution; don't assume publication or choose on their behalf.

## D. Create and publish only after you decide access
Initialize Git locally only in this project folder:

```bash
git init
git branch -M main
git status --short
git add README.md harness.py server.py static tests docs evaluations .gitignore .env.example requirements.txt requirements-dev.txt
git diff --cached --name-only
git diff --cached --stat
```

Review staged files and contents; .env.example is expected, actual .env is not. If a real key was accidentally committed, revoke it before any sharing. Then:

```bash
git commit -m "StudyBridge v0.6: learning agent harness prototype"
```

At https://github.com/new create an empty repository named studybridge; choose private until ready for public review. Do not add duplicate README. Copy GitHub's exact remote URL:

```bash
git remote add origin https://github.com/YOUR_USERNAME/studybridge.git
git push -u origin main
```

You must sign in and decide who can see the project. A public repository shares the source and docs, not a deployed live application. Once verified, use the actual repository URL in the CV; do not include a placeholder link in an application.

Suggested About text: "Local AI learning-coach harness: 4 workflows, Python, DeepSeek adapter, 67 local/mock tests. 4/4 live DeepSeek workflow checks passed."

## E. Resume / update after validation
Use RESUME.md, not the raw test report. Keep honest AI-assisted attribution. If completing live validation, update TEST_REPORT, README, EVALUATION_PROTOCOL (only if evaluation genuinely completed), CV text and interview script to match.


## v0.7 upgrade acceptance
- Extract into a **new folder** (StudyBridge_v0.7), keep the accepted v0.6 folder.
- Install PDF parsing dependency using the same interpreter used to run server: `python3 -m pip install -r requirements.txt`.
- Run the 102 unit / mock / local HTTP tests. Run `node tests/smoke_v07_frontend.js` if Node is available.
- Use samples/ to verify both DOCX and PDF import preview/selection; try default guided flow (hint, small answer, feedback, Next, Back, reset). In real mode verify one answer with actual feedback and usage rather than paying for every step unnecessarily. Test 390px/320px layout if possible.
- Add guided.py, document_import.py, samples/ and new tests when staging; do not stage personal files or API keys. Review GitHub visibility separately.
