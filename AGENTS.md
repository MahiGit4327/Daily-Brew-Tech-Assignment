# Daily Brew project instructions

## Project structure

- `baseline.py`: whole-KB Brew Buddy baseline.
- `improved.py`: keyword retrieval chatbot, local safe responses, and resumable evaluation runner.
- `kb/`: one UTF-8 text file per Knowledge Base entry, each with `id`, `topic`, and `text` fields.
- `eval/questions.txt` and `eval/expected.md`: fixed evaluation questions and answer expectations.
- `results_*.json` and `*_quality_review*.md`: saved evaluation outputs and manual reviews.
- `part_a/`: assignment scaffold; do not assume it is implemented.
- `ai-logs/`, `AI_NOTES.md`, `README.md`: AI-use evidence and project documentation.

## Setup

Run commands from the project root in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Set `GEMINI_API_KEY` privately in `.env`. The baseline reads `GEMINI_MODEL` from the environment; `improved.py` uses its model constant. Never print, commit, paste into source, or include the API key in logs or result files. `.env` is ignored by Git.

## Coding and Knowledge Base conventions

- Use Python's standard four-space indentation and UTF-8 for text and JSON.
- Keep provider calls inside `call_llm()`; keep retrieval deterministic with sorted keyword summation and an explicit ID tie-break.
- Keep KB IDs unique. Preserve `kb-001` through `kb-005` exactly unless the user explicitly approves changing them.
- A new KB file must contain one `id:`, `topic:`, and `text:` field. Avoid duplicate or contradictory facts and do not add medical advice.
- Preserve the local Q11 ingredient fallback, Q14 no-match fallback, and medical priority for `kb-003`.

## API and evaluation safeguards

- Never call Gemini or another external API during local checks. Retrieval tests must not invoke `call_llm()`.
- Make an API call or run an evaluation only after the user explicitly asks for that run. Never print or inspect the API key for diagnostics.
- Before an evaluation, confirm the exact question count and destination path. Do not overwrite an existing result file without explicit user approval.
- Keep resume and atomic-save behavior intact. Do not alter stored answers or token/latency measurements to make a report look better.
- Report model, pricing, and run history only when supported by project evidence; do not invent missing details.

## Protected files and scope

Do not modify `baseline.py`, existing `results_*.json`, `eval/questions.txt`, `eval/expected.md`, `.env`, or Part A/Part C files unless the user explicitly authorizes that exact change. Preserve the original five KB facts. Do not overwrite prior `ai-logs/` records; identify summaries, excerpts, and missing transcripts honestly. Do not change unrelated files while completing a task.

## Local checks

Run the retrieval-only tests with:

```powershell
python -m unittest discover -s tests -v
```

These tests are local and must not call Gemini or run the evaluation. Do not run the full chatbot as a test unless the user explicitly requests it.
