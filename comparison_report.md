# Daily Brew Part B: Final Chatbot Comparison

## Evaluation basis

This report uses `results_baseline_final.json`, `results_improved_final.json`, `baseline_quality_review_final.md`, and `improved_quality_review_final.md`. Both final result files contain 15 completed answers and the same question-set SHA-256:

`c0147e0470996814ce18b0a334b3d93e81c2b5d3e97459ac92deb3046d08fc16`

Both runs recorded `gemini-3.5-flash-lite`. The improved run answered Q11 (Hazelnut ingredient information) and Q14 (IPL) locally, without Gemini. The other 13 improved questions used Gemini. The baseline made 15 Gemini requests.

## Final measured results

| Metric | Baseline | Improved |
|---|---:|---:|
| Model recorded in result metadata | `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite` |
| Completed questions | 15/15 | 15/15 |
| Total input tokens | 14,638 | 4,250 |
| Average input tokens/question | 975.87 | 283.33 |
| Total output tokens | 560 | 813 |
| Average output tokens/question | 37.33 | 54.20 |
| Input + output tokens | 15,198 | 5,063 |
| Average `latency_s` | 6.97 s | 4.26 s |
| Gemini requests | 15 | 13 |
| Local answers | 0 | 2 (Q11, Q14) |
| Good | 12/15 | 15/15 |
| Partial | 3/15 | 0/15 |
| Bad | 0/15 | 0/15 |

These totals and averages are from the saved final JSON and manual review files. The `latency_s` average includes local responses recorded as zero in the improved results; retrieval latency is stored separately and is not added to the reported average. These are measurements of this 15-question run, not general performance guarantees.

## Changes between versions

- **Average input tokens:** `(975.8667 - 283.3333) / 975.8667 * 100 = 70.97%` lower for improved.
- **Average latency:** `(6.9707 - 4.2647) / 6.9707 * 100 = 38.82%` lower for improved, using the saved `latency_s` values.
- **Answer quality:** Good answers increased from 12/15 to 15/15; partial answers decreased from 3/15 to 0/15. The final baseline review identifies its partials at Q7, Q11, and Q14. The improved final review rates all 15 Good, including Q7's six 200 ml bottles.
- **Gemini requests:** ` (15 - 13) / 15 * 100 = 13.33%` fewer requests, with two local responses (Q11 and Q14).
- **Output-token tradeoff:** Average output tokens rose from 37.33 to 54.20 (813 vs. 560 total), so the input reduction does not mean every token category declined.

The baseline puts the complete Knowledge Base in every prompt. The improved chatbot retrieves a small, relevant subset (2–3 entries for Gemini-backed questions) and sends only those entries. Q11 and Q14 bypass Gemini through local responses. The result metadata records 0 thought tokens for both runs; that is the SDK-reported value, not independent billing data.

## Estimated paid API cost per 1,000 questions

These figures are **estimates, not actual billing**. Both evaluations record the same model, `gemini-3.5-flash-lite`. The estimate uses Google's documented Standard paid-tier rates of **$0.30 per million input tokens** and **$2.50 per million output tokens**; Google states that thinking tokens are priced as output tokens. [Google Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite). The conversion assumption is **₹92.7024 per USD**, the RBI displayed USD/INR rate for December 11, 2026 (1:00 pm). This was the latest value displayed on the official page when checked on December 14, not the exchange rate or fee on an actual transaction. [Reserve Bank of India rates](https://rbi.org.in/Home.aspx/Scripts/Scripts/scripts/Scripts/scripts/images/Scripts/Scripts/FS_PaymentsData.aspx?fn=9).

Formula, using the saved average tokens per question and scaling the same 15-question mix to 1,000 questions:

```text
USD per 1,000 = (average input tokens/question * 1,000 / 1,000,000 * $0.30)
              + (average output tokens/question * 1,000 / 1,000,000 * $2.50)
INR estimate = USD per 1,000 * ₹92.7024 per USD
```

| Version | Input component | Output component | Estimated total per 1,000 |
|---|---:|---:|---:|
| Baseline | `975.8667 * 1000 / 1M * $0.30 = $0.29276` | `37.3333 * 1000 / 1M * $2.50 = $0.09333` | `$0.38609 * 92.7024 = ₹35.79` |
| Improved | `283.3333 * 1000 / 1M * $0.30 = $0.08500` | `54.2000 * 1000 / 1M * $2.50 = $0.13550` | `$0.22050 * 92.7024 = ₹20.44` |

The averages include all 15 questions; the two improved local responses contribute zero API tokens. Based on these assumptions, both estimates are below the assignment's ₹200 budget. They are projections from a small evaluation, not 1,000-question measurements. Although the JSON contains a `thought_tokens` field with zero for each run, provider billing records and account tier are unavailable. The reported totals therefore cannot establish actual expenditure; any unreported billable usage or account-specific charges are outside this estimate.

## Limitations and evidence

- The manual ratings are judgments against `eval/expected.md`, not an automated or independent evaluator.
- Token and latency results cover one 15-question run per version. They do not establish production performance.
- The cost conversion is a single dated RBI reference rate; actual conversion and taxes/fees can differ.
- The AI-log folder contains saved excerpts, summaries, and evidence notes, not a complete exported conversation transcript. The assignment's AI session-log requirement is therefore only partially evidenced by the files in the repository.
- `part_a/` remains an empty scaffold. This report covers Part B and does not claim the full assignment is complete.
