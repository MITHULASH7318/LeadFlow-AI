
## Live Prompt Comparison — 17 December 2026

Model: Groq openai/gpt-oss-20b

Evaluation:
- Six identical synthetic cases per prompt.
- Pydantic QualificationData validation.
- Temperature: 0.
- Seven fields evaluated per case.

Results:
- Prompt v1: 97.62% field accuracy, 1.03-second average latency.
- Prompt v2: 97.62% field accuracy, 3.07-second average latency.
- Both prompts: 6/6 valid structured outputs.

Decision:
Prompt v1 was selected as the baseline because it achieved
the same aggregate accuracy with lower latency and cost.

Failure analysis:
- v1 incorrectly extracted a vague AI-help request as a
  specific business need.
- v2 missed an informally expressed budget in a noisy message.

Next improvement:
Strengthen ambiguous-intent handling and informal budget
extraction, then run a targeted regression evaluation.

Limitation:
This is a small six-case comparison, not a statistically
representative benchmark.
