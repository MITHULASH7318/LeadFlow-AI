# LeadFlow AI — Workflow Architecture

```mermaid
flowchart TD
    A[Website Webhook] --> C[Capture and Normalize]
    B[Instagram-style Webhook] --> C
    C --> D{Duplicate Event?}
    D -->|Yes| E[Return Existing Event Result]
    D -->|No| F[Find Existing Contact]
    F --> G{Cross-channel Duplicate?}
    G -->|Yes| H[Merge Contact Details]
    H --> I[Record Activity]
    G -->|No| J[Create CRM Lead]
    J --> K{Opt-out or Sensitive?}
    I --> K
    K -->|Opt-out| L[Suppress Follow-up]
    K -->|Sensitive| M[Human Review]
    K -->|Normal| N[LLM Qualification]
    N --> O[Pydantic Validation]
    O --> P{Valid Output?}
    P -->|No| Q[Retry / Repair]
    Q --> O
    P -->|Yes| R[Store Extracted Fields]
    R --> S[Deterministic Lead Scoring]
    S --> T{Confidence and Guardrails}
    T -->|Low Confidence| M
    T -->|Normal| U{Lead Category}
    U -->|Hot| V[Consultation Invitation]
    U -->|Warm| W[Personalized Follow-up]
    U -->|Cold| X[Nurture Message]
    V --> Y[Simulated Delivery and Audit]
    W --> Y
    X --> Y
    M --> Z[Human Review Activity]
    L --> AA[Record Opt-out]
    Q --> AB[Error Queue on Failure]
    Y --> AC[CRM Activity History]
```

## Workflow stages

1. **Capture:** Receive and normalize website or Instagram-style webhook payloads.
2. **Deduplicate:** Reject repeated webhook events and identify existing contacts by email or phone.
3. **Guardrails:** Detect opt-outs, complaints, legal threats, abusive content and requests for human assistance.
4. **Qualify:** Extract business need, budget, timeline, decision-making authority, company and location.
5. **Validate:** Validate structured output with Pydantic and attempt repair when needed.
6. **Store:** Persist lead data and activity history.
7. **Score:** Apply deterministic business rules.
8. **Act:** Generate a category-specific follow-up or escalate to a human.
9. **Audit:** Record workflow activity and failures.

## Reliability

- Duplicate webhook events are checked using source and event identifiers.
- Cross-channel contacts are matched using normalized email and phone.
- LLM calls use retry and repair handling.
- Failed processing is recorded in an error queue.
- Opted-out leads are not sent automated follow-ups.
- Status changes are controlled by a state-transition function.

## Prototype boundaries

External message delivery and consultation booking are simulated. The prototype generates a meeting invitation but does not reserve a real calendar slot.