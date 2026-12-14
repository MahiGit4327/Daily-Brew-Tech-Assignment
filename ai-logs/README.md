# AI session log inventory

## Scope and completeness

This folder preserves the AI-related records that were available in the project. It is **not a complete export of the Codex session history**. Only two files contain saved prompt-and-response excerpts. Their completeness and provenance cannot be independently verified from the files alone. Other files are summaries, implementation notes, or an availability note; they are not transcripts. No missing messages, dates, or conversations have been reconstructed.

## AI tools and their roles

- **OpenAI Codex** was used as the coding assistant for project planning, Knowledge Base and evaluation work, chatbot implementation and review, debugging, and documentation. The files below preserve only selected parts of that work.
- **Google Gemini API** was called by the Daily Brew chatbot during saved evaluations. Its structured answers and usage measurements are in the result JSON files in the project root. Those outputs are evaluation artifacts, not Codex session transcripts or exports of the assistant-user conversations.

## Available records

| File | Record type | What it contains | Transcript status |
|---|---|---|---|
| `02-knowledge-base.md` | Saved prompt/response excerpt | A saved user prompt and Codex response for Knowledge Base creation, including the entry-list response. | Selected excerpt; not a complete session transcript. |
| `03-baseline.md` | Evidence-based implementation note | A summary of baseline behavior checked against project files. It explicitly says the original implementation conversation was unavailable and was not reconstructed. | Summary, not a transcript. |
| `04-Improved-Chatbot.md` | Saved prompt/response excerpts | Several saved user prompts and Codex responses about improved retrieval, code review, findings, and related changes. The file itself warns that it is incomplete and describes earlier retrieval states. | Multiple excerpts; not a complete session transcript. |
| `05-improved-chatbot-timeout-issue.md` | Incident note | Summary of the long-running evaluation issue, investigation, and historical state. Later timeout and resume fixes are present in current code. | Summary, not a transcript. |
| `06-improved-chatbot-review-fixes.md` | Implementation note | Summary of review findings and code changes, including retrieval and atomic result saving. Its retrieval details are explicitly historical and later superseded. | Summary, not a transcript. |
| `07-improved-chatbot-review-fixes-prompt.md` | Availability note | States that the exact prompt for the related task was not preserved. It does not recreate that prompt. | Note, not a transcript. |
| `08-improved-evaluation-run.md` | Evaluation note | Summary of an earlier improved evaluation saved as `results_improved.json`; it is not the later final evaluation record. | Summary, not a transcript. |
| `09-Retrospective-Activity-Records.md` | Retrospective record | Retrospective summaries of five Part B activities whose original prompts or complete responses were not preserved, including baseline debugging, evaluation-set preparation, manual review, documentation, and final security checks. | Retrospective; not an original transcript. |
| `10-Final-Implementation-and-Evaluation-Records.md` | Retrospective implementation and evaluation record | Summarizes the final Knowledge Base and chatbot implementation, retrieval and fallback behavior, local checks, final evaluation metrics, quality ratings, token and latency comparison, and estimated cost. | Retrospective; not an original transcript. |
| `.gitkeep` | Empty placeholder | Keeps the directory present when empty. | No conversation content. |
| `README.md` | This inventory | Explains the saved record types and their limitations. | Documentation, not a transcript. |

The final evaluation answers and measurements are stored in `results_baseline_final.json` and `results_improved_final.json`. These files do not contain the actual conversation history and must not be presented as session transcripts.

## Assignment status

The project preserves the available excerpts and notes without labeling them as complete conversations. The assignment's AI session-log requirement is **partially satisfied only**: the complete Codex conversation export is not available in this project. If the interface provides a genuine export, it can be added as a separate, clearly identified original record. Do not fill gaps by writing reconstructed dialogue.