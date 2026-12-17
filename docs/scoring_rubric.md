# LeadFlow AI — Lead Scoring Rubric

## Purpose

Classify inbound leads consistently using explicit qualification signals. The scoring engine is deterministic and separate from LLM extraction.

## Scoring table

| Qualification signal | Condition | Points |
|---|---|---:|
| Business need | Specific business problem or solution | 25 |
| Budget | Explicit budget disclosed | 20 |
| Urgent timeline | Immediate, urgent, ASAP, within 7 or 30 days | 20 |
| Near-term timeline | Within a month or quarter | 12 |
| Future timeline | Other stated timeline | 5 |
| Decision-maker | Explicitly confirmed | 15 |
| Company | Company identified | 10 |
| Contact | Email or phone available | 10 |

Maximum score: 100.

The application caps the total at 100.

## Categories

| Score | Category | Action |
|---|---|---|
| 70–100 | Hot | Consultation invitation |
| 40–69 | Warm | Personalized follow-up |
| 0–39 | Cold | Nurture |

## Confidence and escalation

The workflow uses a configurable low-confidence threshold of 0.65.

Leads below this threshold are routed for human review instead of normal automated follow-up.

Sensitive content, complaints, legal threats, abusive messages, requests for a human and opt-outs are handled through guardrails.

## Conservative scoring principles

- Do not award business-need points for vague interest or casual browsing.
- Do not infer an undisclosed budget.
- Unknown decision-making authority earns zero points.
- Missing timeline earns zero points.
- Do not fabricate urgency or purchasing intent.
- Low information should not automatically be interpreted as high intent.

## Example

A lead has:
- Specific business need: 25
- Budget disclosed: 20
- Urgent timeline: 20
- Decision-maker confirmed: 15
- Company identified: 10
- Contact details available: 10

Total: 100 points — Hot.

A lead that is simply browsing with no budget or defined requirement receives no business-need points and is classified conservatively.

## Important distinction

The score measures observed qualification signals, not guaranteed purchase probability. It should support prioritization, not replace human judgment.