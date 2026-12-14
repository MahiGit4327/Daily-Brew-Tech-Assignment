Final Implementation and Evaluation Records – Part B

Record type: Retrospective development and evaluation record.

Important: This document records verified implementation details and final results. It is not an original Codex transcript.

1. Knowledge Base Creation

The Knowledge Base was created in the "kb/" folder.

It contains 18 text files:

- 5 original entries from the assignment.
- 10 additional realistic customer-support entries.
- 3 further entries covering caffeine guidance, instant coffee preparation, and offer eligibility.

Each entry contains:

- ID
- Topic
- Text

The Knowledge Base covers brewing, storage, caffeine, products, offers, and order support.

2. Knowledge Base Validation

The Knowledge Base was checked for:

- Unique entry IDs.
- Required fields.
- Original five facts.
- Correct storage and brewing information.

The final audit confirmed 18 valid entries and consistency of the original five facts with the assignment requirements.

3. Baseline Chatbot Implementation

The baseline implementation is in "baseline.py".

Its main behaviour:

- Loads all Knowledge Base entries for every question.
- Sends the complete Knowledge Base to the Gemini model.
- Generates an answer using the question and Knowledge Base.
- Records input tokens, output tokens, and latency.

The implementation builds on the provided baseline logic.

4. Improved Chatbot Implementation

The improved implementation is in "improved.py".

It uses Knowledge Base retrieval to reduce the amount of context sent to the model.

Main features:

- Keyword-based retrieval.
- Case and punctuation normalization.
- Hinglish keyword support.
- Selection of relevant Knowledge Base entries.
- Maximum three selected entries.
- Medical-question prioritization.
- Local fallback responses for unsupported and off-topic questions.

5. Retrieval Logic and Knowledge Base Selection

The improved chatbot retrieves relevant entries instead of sending the complete Knowledge Base.

For the 13 Gemini-backed evaluation questions, the implementation selects 2–3 relevant entries.

The remaining two questions use local fallback responses.

This reduces unnecessary input tokens while keeping relevant context available.

6. Medical and Off-topic Fallback Handling

Medical questions prioritize the safety guidance in "kb-003".

The chatbot does not provide medical advice and refers users to a doctor for medical concerns.

For the unanswerable Hazelnut ingredient question, it states that the information is unavailable and recommends contacting support.

For the unrelated IPL question, it uses a local off-topic response instead of calling Gemini.

7. Local Testing and Debugging

Local tests were used to check:

- Knowledge Base loading and validation.
- Retrieval selection.
- Relevant entry limits.
- Medical-question prioritization.
- Local fallback behaviour.
- Result saving and resume behaviour.

The improved chatbot also uses incremental result saving and a longer timeout to handle slow requests.

The final implementation was checked without requiring additional Gemini API calls.

8. Final Baseline Evaluation

The baseline evaluation was run using 15 questions.

Model: gemini-3.5-flash-lite

Metric| Result
Successful questions| 15/15
Average input tokens| 975.87
Average output tokens| 37.33
Average latency| 6.97 seconds
Manual quality review| 12 Good, 3 Partial, 0 Bad

No failed, incomplete, or empty answers were reported.

9. Final Improved Evaluation

The improved evaluation was run using the same 15 questions and model.

Model: gemini-3.5-flash-lite

Metric| Result
Successful questions| 15/15
Average input tokens| 283.33
Average output tokens| 54.20
Average latency| 4.26 seconds
Manual quality review| 15 Good, 0 Partial, 0 Bad

Thirteen questions used Gemini. Two questions used local fallback responses without API calls.

No failed, incomplete, or empty answers were reported.

10. Final Token, Latency and Cost Comparison

Both versions were evaluated using the same question set and model.

Metric| Baseline| Improved
Average input tokens| 975.87| 283.33
Average output tokens| 37.33| 54.20
Average latency| 6.97 sec| 4.26 sec
Good answers| 12/15| 15/15
Estimated cost per 1,000 questions| ₹35.79| ₹20.44

The improved chatbot reduced average input tokens by approximately 70.97% and average latency by approximately 38.82%.

The cost figures are estimates based on the documented model pricing and exchange-rate assumptions, not actual billing records.

11. Final Result Files

The final evaluation outputs are:

- "results_baseline_final.json"
- "results_improved_final.json"

Both contain 15 successful results and have matching question-set hashes.

Question-set hash:

"c0147e0470996814ce18b0a334b3d93e81c2b5d3e97459ac92deb3046d08fc16"

Record Limitation

This document summarizes verified implementation and evaluation outcomes. It does not claim to reproduce the original Codex prompts, responses, or complete session history.