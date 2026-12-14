# Daily Brew: Brew Buddy Assignment

## Project overview

Daily Brew is a fictional coffee brand. This take-home project implements Part B, a Knowledge Base grounded customer assistant with a whole-KB baseline and a keyword retrieval version. The assignment also requires Part A or Part C; the `part_a/` directory here is only an empty scaffold, so the complete assignment is not yet finished.

The final evaluations use the same 15 questions and record `gemini-3.5-flash-lite` for both versions. See [comparison_report.md](comparison_report.md) for calculations and cost assumptions.

## Features

### Baseline chatbot

- Reads the 15 questions in `eval/questions.txt`.
- Loads the entire Knowledge Base and includes it in each Gemini prompt.
- Uses Gemini Interactions API through a separate provider call.
- Records answer, input/output/thought token counts, model ID, and latency.
- Saves final evaluation metadata and results to `results_baseline_final.json`.
- Uses the KB safety direction for health questions.

### Improved chatbot

- Loads 18 structured text entries from `kb/`.
- Uses deterministic keyword matching and relevant aliases, including Hinglish terms, to retrieve context.
- Sends 2–3 selected relevant entries for Gemini-backed questions instead of the entire KB.
- Answers Q11 (unavailable Hazelnut ingredient detail) and Q14 (off-topic IPL) locally; these do not use Gemini.
- Prioritizes the health-safety entry for medical questions and directs customers to consult a doctor without offering medical advice.
- Uses a 180-second request timeout, one SDK attempt, and no automatic continuation.
- Saves answers incrementally with atomic replacement and resumes from saved results.
- Records model, token counts, response latency, retrieval latency, and local-fallback status in `results_improved_final.json`.

### Part A status

The product page and date-controlled offer banner are not implemented. The files in `part_a/` are empty placeholders; this README does not present them as working features.

## Question and answer flow

```mermaid
flowchart TD
  Q[15 fixed evaluation questions] --> B[Baseline: load all KB entries]
  B --> BP[Put complete KB in prompt]
  BP --> G1[Gemini]
  G1 --> BR[Save answer and measurements]
  Q --> I[Improved: rank relevant KB entries]
  I --> D{Local safe response applies?}
  D -- Q11 or Q14 --> L[Return local answer]
  D -- No --> C[Send 2-3 relevant entries to Gemini]
  L --> IR[Save answer, fallback flag, and measurements]
  C --> IR
```

Both result files use the same question-set SHA-256: `c0147e0470996814ce18b0a334b3d93e81c2b5d3e97459ac92deb3046d08fc16`.

## Project structure

| Path | Purpose |
|---|---|
| `baseline.py` | Whole-KB baseline evaluation. |
| `improved.py` | Retrieval, local safe responses, and resumable evaluation. |
| `kb/` | 18 individual entries with ID, topic, and information text. |
| `eval/questions.txt` | Shared 15-question evaluation set. |
| `eval/expected.md` | Expected facts and safety criteria for manual grading. |
| `results_baseline_final.json` | Final baseline run and metadata. |
| `results_improved_final.json` | Final improved run and metadata. |
| `baseline_quality_review_final.md` | Manual final baseline ratings. |
| `improved_quality_review_final.md` | Manual final improved ratings. |
| `comparison_report.md` | Metrics, reductions, and cost estimate methodology. |
| `tests/` | Local tests; no Gemini calls. |
| `AI_NOTES.md` | Evidence-based notes on AI mistakes and user decisions. |
| `AGENTS.md` | Project-specific implementation and safety instructions. |
| `ai-logs/` | Available excerpts, summaries, and evidence notes; not a complete transcript export. |
| `.env.example` | Safe configuration template containing a placeholder key. |
| `.gitignore` | Includes an ignore rule for `.env` and Python cache files. |
| `part_a/` | Empty scaffold; no runnable page or banner. |

Earlier result JSONs and reviews are retained as historical artifacts. The final comparison uses only the two final result files and their final manual reviews.

## Technologies

- Python 3.11+ for chatbot and evaluation scripts.
- `google-genai` for Gemini Interactions API calls.
- `python-dotenv` for local configuration.
- `certifi` for a trusted CA bundle used by the baseline's verified TLS setup.
- HTML, CSS, JavaScript, and JSON appear only in the unimplemented Part A scaffold.
- Mermaid diagrams are documentation only.

Direct dependencies are pinned in `requirements.txt`.

## Setup and installation

### Fresh checkout

In PowerShell from the project root:

```powershell
py --version
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The project was set up with Python 3.13.7. Package installation time depends on network and cache; setup/download time is separate from the short local demonstration below.

### Configure Gemini

For API-backed runs, create `.env` from the template if needed:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

Put your own key only in the ignored local `.env`. The `GEMINI_API_KEY` value in `.env.example` is a placeholder, not a working credential. Never put a real key in source, logs, result files, screenshots, or Git. The project has a `.env` ignore rule. This checkout has no Git metadata, so whether a secret has ever been tracked cannot be verified.

## Running the project

### Baseline evaluation

On a fresh copy with dependencies and `.env` configured:

```powershell
python baseline.py
```

The final run used a process-level model override so it matched the improved model:

```powershell
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"
python baseline.py
if ($LASTEXITCODE -ne 0) { throw "Baseline evaluation failed." }
Remove-Item Env:GEMINI_MODEL
```

The script saves to `results_baseline_final.json`. That file already exists in this checkout; evaluation safeguards should stop rather than overwrite it. Do not delete or replace saved results to rerun. Use a separately approved output destination for any new run.

### Improved evaluation

```powershell
python improved.py
```

`results_improved_final.json` already contains all 15 answers. The resumable runner reports completion and skips saved questions, so it makes no new API calls for this completed evaluation. On a fresh destination, Q11 and Q14 are local and the other questions may call Gemini.

### Local demonstration (no API)

After installation, demonstrate the local IPL fallback:

```powershell
python -c "from improved import answer; print(answer('Who won the latest IPL season?')['answer'])"
```

This returns the local safe response without an API key. This is demonstration runtime; environment creation and package downloads are separate setup time.

Optional local tests:

```powershell
python -m unittest discover -s tests -v
```

These tests check local behavior and retrieval, not a full evaluation.

## Final evaluation results

| Measure | Baseline | Improved |
|---|---:|---:|
| Model recorded | `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite` |
| Questions completed | 15/15 | 15/15 |
| Input tokens total / average | 14,638 / 975.87 | 4,250 / 283.33 |
| Output tokens total / average | 560 / 37.33 | 813 / 54.20 |
| Thought tokens recorded | 0 | 0 |
| Average response latency | 6.97 s | 4.26 s |
| Gemini requests | 15 | 13 |
| Local responses | 0 | Q11 and Q14 |
| Good / Partial / Bad | 12 / 3 / 0 | 15 / 0 / 0 |

Improved reduced average input tokens by **70.97%**, average latency by **38.82%**, and Gemini requests by **13.33%** (two requests). Good answers increased by three, from 12/15 to 15/15. Average output tokens increased by 45.18%, from 37.33 to 54.20. Final manual ratings are in the review files. Q7 is Good for improved and Partial for baseline because the baseline answer omits bottle size.

Latency is the recorded `latency_s` average across all 15 answers, including the two local improved responses recorded at zero seconds. Improved retrieval timing is separate. These 15-question measurements are not production guarantees.

### Estimated cost

These are **estimated paid-tier costs, not actual billing**. Both runs recorded the same model. Google's published Standard price for `gemini-3.5-flash-lite` is $0.30 per million input tokens and $2.50 per million output tokens; Google states thinking tokens are priced as output tokens. [Official Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite).

The conversion assumption is RBI's displayed USD/INR rate **₹92.7024 per USD on December 11, 2026 at 1:00 pm**. It is the latest value displayed on the official page when checked on December 14, not a transaction quote. [Reserve Bank of India rates](https://rbi.org.in/Home.aspx/Scripts/Scripts/scripts/Scripts/scripts/images/Scripts/Scripts/FS_PaymentsData.aspx?fn=9).

```text
USD/1,000 = (average input tokens * 1,000 / 1,000,000 * $0.30)
          + (average output tokens * 1,000 / 1,000,000 * $2.50)
INR estimate = USD/1,000 * ₹92.7024 per USD
```

| Version | Calculation | Estimate per 1,000 questions |
|---|---|---:|
| Baseline | `(975.8667*1000/1M*$0.30 + 37.3333*1000/1M*$2.50) * 92.7024` | **₹35.79** |
| Improved | `(283.3333*1000/1M*$0.30 + 54.2000*1000/1M*$2.50) * 92.7024` | **₹20.44** |

Improved averages include Q11 and Q14 as zero API tokens. Result metadata reports zero thought tokens, but account tier and billing records are unavailable. The estimates cannot establish actual spend and may omit unreported billable usage, account-specific charges, or transaction fees. Under these assumptions both are below ₹200.

## AI use and session evidence

`AI_NOTES.md` records three project issues and corrections, plus one user decision against an AI suggestion. `ai-logs/README.md` distinguishes prompt/response excerpts from later summaries and notes. The folder does **not** contain complete exported session transcripts, so the assignment's session-log requirement is only partially evidenced. Missing conversations have not been reconstructed.

## Limitations and what I would improve with another week

- Part A's product page and offer banner remain unimplemented; completing Part A or Part C is required for the full assignment.
- The evaluation has 15 questions. I would broaden it and repeat runs to measure variability.
- I would retain regression tests for local fallback routing and medical safety.
- I would build the data-driven product page and date-controlled offer banner, then add a simple interactive chat interface.
- I would preserve genuine session exports where supported and record evaluation metadata consistently.

## Five-minute reviewer path

If Python and dependencies are already available, this local path takes only a few minutes and makes no API calls:

1. Open PowerShell in the repository root; activate `.venv` if available.
2. Run the local IPL fallback command above.
3. Review `comparison_report.md` and the two final quality reviews.
4. Optionally run `python -m unittest discover -s tests -v`.

Fresh environment creation and package installation are setup time and may take longer than five minutes. Do not run the full evaluation as part of this quick demonstration.