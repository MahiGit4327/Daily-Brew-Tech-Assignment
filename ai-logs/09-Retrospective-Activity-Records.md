Retrospective Activity Records – Part B

Purpose: This document supplements the available AI session excerpts and implementation notes. It records activities that were performed during development but whose original prompts or complete AI responses were not preserved.

Important: These are retrospective summaries based on the available project files, evaluation results, and recorded development decisions. They are not original AI conversation transcripts.

---

1. Baseline Chatbot Debugging and Error Fixing

Coverage: Retrospective summary

During baseline chatbot execution, API connectivity issues occurred in the development environment.

The following issues and checks were performed:

- Investigated the API connection failure.
- Identified a local socket permission issue in the Codex execution environment.
- Tested HTTPS connectivity from normal PowerShell.
- Encountered certificate verification problems during Python HTTPS testing.
- Updated the "certifi" dependency.
- Added an explicit certificate verification context to the Gemini client configuration in "baseline.py".
- Configured the request to use one attempt and a 180-second timeout.

After the changes, the baseline evaluation was successfully executed in normal PowerShell.

Final outcome:

- 15 out of 15 questions completed successfully.
- No failed or empty answers.
- Average latency: 6.97 seconds.

No Gemini API key was exposed during debugging.

---

2. Evaluation Questions and Expected Answers

Coverage: Retrospective summary

The evaluation dataset was prepared to test common Daily Brew customer-support scenarios.

It contains exactly 15 questions covering:

- Cold brew preparation.
- Storage after opening.
- Coffee bean storage.
- Caffeine information.
- Instant coffee preparation.
- Product range.
- Product quantity and pricing.
- Discounts and offers.
- Hinglish customer queries.
- Delayed order and delivery questions.
- Unanswerable product ingredient information.
- Pregnancy-related medical questions.
- Heart-condition-related medical questions.
- An unrelated IPL question.
- An angry customer complaining about a delayed order.

The expected-answer guidance was prepared in "eval/expected.md".

The evaluation dataset was used for both baseline and improved chatbot testing.

Final outcome:

- Exactly 15 questions.
- Both final result files contain 15 results.
- Both evaluations use the same question set and matching question hash.

---

3. Manual Answer Quality Review

Coverage: Retrospective summary

Both chatbot versions were manually reviewed against the expected-answer guidance.

Answers were classified as Good, Partial, or Bad.

Baseline results

Rating| Count
Good| 12
Partial| 3
Bad| 0

The three partial answers had these limitations:

- Q7 did not clearly mention the 200 ml bottle size.
- Q11 did not clearly state that ingredient information was unavailable in the Knowledge Base.
- Q14 did not explicitly explain that IPL information was outside the available Knowledge Base.

Improved chatbot results

Rating| Count
Good| 15
Partial| 0
Bad| 0

The improved chatbot addressed the identified limitations.

Medical questions avoided giving medical advice, and the chatbot used safe responses for unsupported and off-topic questions.

Final outcome: The improved chatbot received 15 Good answers out of 15 in the manual review.

---

4. README and Documentation Updates

Coverage: Retrospective summary

The project documentation was updated to reflect the final implementation and evaluation.

Files reviewed or updated included:

- "README.md"
- "comparison_report.md"
- "AI_NOTES.md"
- "AGENTS.md"

The documentation covers:

- Project setup and execution instructions.
- Baseline and improved chatbot architecture.
- Knowledge Base and evaluation details.
- Final evaluation metrics.
- Token usage and latency comparison.
- Estimated API costs and calculation assumptions.
- Known limitations and future improvements.
- AI mistakes and decisions made during development.

The cost estimates were documented as estimates rather than actual API billing.

Final outcome: Documentation reflects the final evaluation results and project limitations.

---

5. Final Verification and Git/API-Key Security

Coverage: Retrospective summary

A final documentation and implementation audit was performed against the assignment requirements.

The audit verified:

- 18 Knowledge Base entries with unique IDs.
- Original Knowledge Base facts.
- Baseline chatbot implementation.
- Improved chatbot implementation.
- Exactly 15 evaluation questions.
- Matching question hashes in both final evaluation files.
- Final metrics and cost documentation.
- Manual answer quality reviews.
- AI log limitations.

The audit also identified that complete Codex transcripts were not available.

Git and API-key protection

A local Git repository was initialized.

The following checks were completed:

- ".env" is ignored by Git.
- ".env" is not tracked.
- ".env.example" contains an API-key placeholder.
- No files were staged or committed during the security verification.
- No GitHub push was performed.

A Git ownership warning was resolved in the user's normal PowerShell environment using a project-specific "safe.directory" setting.

No API key was read, displayed, or copied.

Final outcome: Git and API-key protection checks passed. Complete AI session transcripts remain unavailable.

---

Limitation

This document is a retrospective record, not a reconstruction of missing AI conversations. Original prompts and responses are included only where they were preserved in the other files inside "ai-logs/".