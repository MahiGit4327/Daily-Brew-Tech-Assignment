# Baseline implementation evidence

**Record type:** evidence-based project summary, not a conversation transcript.

The prior file was empty. The following statements are verifiable from the current project files:

- `baseline.py` loads text from `kb/*`, reads questions from `eval/questions.txt`, and sends the complete KB in each Gemini Interactions API prompt.
- `call_llm()` returns answer text plus provider-reported input and output tokens; `answer()` records these with response latency.
- A complete 15-question baseline result is present in `results_baseline.json`; the corresponding manual ratings are in `baseline_quality_review.md`.
- The historical baseline model is not recorded in that result file. `.env.example` is a template and does not prove which model was used for the saved run.

The original implementation conversation was not present in the empty file. No prompt or response has been reconstructed here.
