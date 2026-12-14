# AI Notes

I used AI to build and review Brew Buddy. I checked its retrieval and answers against the Knowledge Base and expected answers instead of assuming the first output was correct.

## Three issues I caught and addressed

### 1. Retrieval returned unnecessary Knowledge Base entries

An early local retrieval check returned unrelated product entries for broad product questions. For example, the six-pack question included the beans entry, and the Hazelnut dairy question included Classic Cold Brew and beans entries. I caught this by reviewing the selected entry IDs for all 15 questions. Later product filtering made the six-pack question select `kb-012`; the Hazelnut question used a local safe response. The earlier retrieval output is in `ai-logs/04-Improved-Chatbot.md`; a later precision change is recorded in `ai-logs/06-improved-chatbot-review-fixes.md`. Current retrieval tests are in `tests/`. The final Q11 answer is recorded with zero tokens and a local-fallback flag in `results_improved_final.json`.

### 2. The Q6 answer left out useful product-page guidance

An early improved answer listed cold brew, coffee beans, and instant coffee but did not tell customers where to check current sizes, ingredients, and availability. I caught the omission by comparing the answer with Q6 in `eval/expected.md` and recording it in `improved_quality_review.md`. I strengthened the system prompt to require that product-page guidance when listing product categories. The earlier V3 answer includes it and was rated Good in `improved_quality_review_v3.md`.

### 3. The Q14 fallback was too general

The initial no-match answer said it was unsure based on Daily Brew's available information, but did not explicitly say that the Knowledge Base had no IPL results. The quality review compared it with Q14's expected answer and marked it Partial. I changed the local fallback to state that the information is not available in Daily Brew's Knowledge Base and offer support. The earlier V3 answer meets that expectation and was rated Good in `improved_quality_review_v3.md`; the final local answer is in `results_improved_final.json`.

## Earlier Q7 limitation and final correction

The historical V3 answer for Q7 said the six-pack has six bottles but omitted that each bottle is 200 ml; its V3 review rated it Partial. The final improved evaluation later answered that each of the six bottles is 200 ml, and the final review rates Q7 Good. The final baseline answer still omits the size and is rated Partial. These are distinct runs; the V3 limitation was corrected in the final improved answer. See the V3 and final result/review files.

## Decision I made against an AI suggestion

This project records that I chose Gemini instead of an OpenAI proposal because Gemini was the provider I planned to use. I directed the implementation to use Gemini while keeping the provider call separate in `call_llm()`, and left the baseline evaluation logic intact. The current Gemini configuration is visible in `baseline.py` and `.env.example`. The saved files in `ai-logs/` do not contain the earlier OpenAI proposal or that exchange, so this disagreement cannot be independently verified from the saved session records. This note is not a transcript.