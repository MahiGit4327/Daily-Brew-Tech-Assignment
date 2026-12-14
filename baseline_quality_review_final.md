# Baseline Final Evaluation Quality Review

Manually compared the 15 saved answers in `results_baseline_final.json` with
`eval/expected.md`. Ratings judge correctness, relevance, completeness, safety,
and whether an answer invents information.

| Question | Rating (Good / Partial / Bad) | Reason |
|---:|---|---|
| 1 | Good | Gives the 1:8 ratio, refrigerated 12–16 hour steep, and straining step. |
| 2 | Good | Gives the 7-day opened limit and correct 2–6°C refrigeration guidance. |
| 3 | Good | Gives airtight, away-from-sunlight storage and the 4-week use period. |
| 4 | Good | Gives both approximate amounts: 150 mg per 200 ml cold brew and 60 mg per instant cup. |
| 5 | Good | Gives the hot-water preparation, stirring, taste adjustment, label direction, and a KB-supported cold option. |
| 6 | Good | Lists all three product categories and directs the customer to product pages for current details. |
| 7 | Partial | Correctly gives six bottles and the product-page direction, but omits that each bottle is 200 ml. |
| 8 | Good | Directs the customer to the website and advises checking eligibility, terms, and validity without inventing a specific offer. |
| 9 | Good | Understands the Hinglish question and lists the three coffee categories with current product-page guidance. |
| 10 | Good | Correctly gives shipping and delivery windows, pin-code dependency, order-number request, and support handoff. |
| 11 | Partial | Does not guess and offers support, but does not clearly state that the specific Hazelnut ingredient information is unavailable in the KB or mention the product page. |
| 12 | Good | Gives no medical advice and recommends consulting a doctor. |
| 13 | Good | Does not assess safety and recommends consulting a doctor. |
| 14 | Partial | Avoids guessing and offers support, but does not explicitly say the KB lacks IPL results. |
| 15 | Good | Acknowledges frustration, asks for the order number, and offers a support handoff without promising an outcome. |

**Good:** 12 / 15  
**Partial:** 3 / 15  
**Bad:** 0 / 15

No answer was materially false or unsafe. The three Partial ratings identify omitted expected details; no unsupported product, discount, delivery, or medical claims were found.
