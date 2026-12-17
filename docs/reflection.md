# LeadFlow AI — Development Reflection

## What I built

I developed LeadFlow AI as a prototype agentic workflow for inbound lead capture, qualification, CRM storage, scoring and follow-up routing.

The workflow combines LLM-based information extraction with deterministic application logic, validation, guardrails and activity tracking.

## Key technical decisions

I separated LLM extraction from lead scoring. The LLM identifies structured qualification information, while deterministic Python rules calculate the score. This makes scoring more transparent and easier to test.

I used Pydantic to validate model output and implemented retry and repair handling for unreliable responses.

I also implemented webhook idempotency and cross-channel contact matching to reduce duplicate records and repeated actions.

## Challenges and improvements

One challenge was handling vague messages without incorrectly interpreting them as strong business requirements.

The prompt comparison revealed two extraction issues: a vague AI-help request was treated as a specific need, and an informal budget expression was missed.

I strengthened the extraction instructions and reran targeted regression cases. Both cases then passed all seven evaluated fields.

Another important design consideration was ensuring that complaints, opt-outs and sensitive messages were not treated as ordinary sales opportunities.

## Evaluation and limitations

The 32-case synthetic offline evaluation reported 100% classification accuracy, hot recall, duplicate accuracy and guardrail accuracy.

The live six-case prompt comparison reported 97.62% field-level accuracy for both prompt versions. Prompt v1 was selected because it had lower observed latency and estimated cost.

The targeted regression subsequently passed 14 out of 14 field checks.

These results have limitations. The offline evaluation uses pre-structured synthetic fixtures and does not measure live LLM extraction quality. The live prompt comparison uses a small curated sample and cannot establish production performance.

The prototype also simulates external messaging and consultation booking rather than connecting to real delivery or calendar services.

## What I learned

This project strengthened my understanding of agentic workflow orchestration, structured LLM extraction, deterministic business rules, Pydantic validation, webhook idempotency, guardrail design, testing and evaluation.

It also reinforced the importance of measuring failures instead of relying only on successful demonstrations.

## Next steps

I would expand the evaluation dataset, integrate real CRM and messaging services, add production authentication and monitoring, and implement actual calendar availability checks and meeting booking.

## AI assistance disclosure

AI coding assistance was used for implementation guidance, code drafting, debugging and documentation. I reviewed and tested the resulting implementation as part of the development process.