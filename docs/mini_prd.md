# LeadFlow AI — Mini Product Requirements Document

## 1. Product overview

**Product:** LeadFlow AI  
**Type:** AI-powered lead qualification and follow-up automation  
**Target users:** Sales teams, small businesses and service providers.

LeadFlow AI reduces manual lead qualification by capturing inbound enquiries, extracting relevant business information, assigning priority scores and generating appropriate follow-up actions.

## 2. Problem statement

Businesses receive enquiries from multiple channels. Manually reviewing each enquiry, identifying purchase intent, maintaining CRM records and following up consistently takes time.

LeadFlow AI aims to automate these repetitive steps while preserving human oversight for uncertain or sensitive cases.

## 3. Objectives

- Support multiple inbound lead sources.
- Convert unstructured messages into validated qualification data.
- Prioritize leads using explainable scoring rules.
- Prevent duplicate CRM records and repeated webhook actions.
- Generate appropriate follow-up messages.
- Protect opted-out contacts.
- Escalate sensitive or uncertain cases to human review.
- Maintain an auditable activity history.

## 4. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Accept website and Instagram-style webhooks | High |
| FR-02 | Validate inbound payloads | High |
| FR-03 | Extract qualification data using an LLM | High |
| FR-04 | Validate extracted data with Pydantic | High |
| FR-05 | Score leads as Hot, Warm or Cold | High |
| FR-06 | Store leads and activity history | High |
| FR-07 | Detect duplicate events and contacts | High |
| FR-08 | Generate category-specific follow-ups | High |
| FR-09 | Enforce opt-out and sensitive-case guardrails | Critical |
| FR-10 | Route low-confidence leads to human review | High |
| FR-11 | Record failures for investigation | Medium |
| FR-12 | Maintain status transition rules | High |

## 5. Non-functional requirements

- Structured and schema-validated model output.
- Configurable LLM timeout and retry behavior.
- Environment-based secret management.
- Idempotent webhook processing.
- Explainable lead scores.
- Activity logging for important workflow decisions.
- Synthetic data for development and testing.
- Conservative handling of uncertainty.

## 6. User journey

1. A prospective customer submits an enquiry.
2. The appropriate webhook receives the message.
3. The system checks duplicate events and existing contacts.
4. Guardrails inspect the message.
5. The LLM extracts qualification details.
6. Pydantic validates the extraction.
7. The scoring engine assigns a category.
8. The routing service selects a follow-up or human review.
9. The CRM record and activity history are updated.

## 7. Success metrics

The prototype is evaluated using:
- Classification accuracy.
- Hot-lead recall.
- Duplicate detection accuracy.
- Guardrail routing correctness.
- Structured extraction accuracy.
- Processing latency.
- Estimated model cost per lead.

The current offline benchmark contains 32 synthetic cases. Live prompt comparison uses six curated cases per prompt. These are prototype evaluation results, not production SLAs.

## 8. Assumptions

- Website and Instagram integrations are simulated through webhook payloads.
- Groq provides the LLM inference service.
- SQLite is sufficient for a local prototype.
- Meeting invitations are generated but not actually booked.
- No real customer personal data is required for evaluation.

## 9. Out of scope

- Production Instagram OAuth and messaging integration.
- Real Teams or Google Meet calendar booking.
- Production-grade multi-tenant CRM deployment.
- Payment processing.
- Autonomous negotiation or pricing commitments.

## 10. Future enhancements

- Integrate real CRM platforms.
- Add authenticated social-media integrations.
- Implement actual calendar availability and booking.
- Introduce role-based access and multi-tenant storage.
- Add delivery-provider integrations and retry workers.
- Expand evaluation with independently reviewed real-world-style datasets.
- Add monitoring, cost tracking and model-performance dashboards.