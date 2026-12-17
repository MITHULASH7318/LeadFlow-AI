# LeadFlow AI — Offline Evaluation Report

- Dataset size: 32
- Classification cases: 29
- Classification accuracy: 100.00%
- Hot recall: 100.00%
- Duplicate detection accuracy: 100.00%
- Guardrail accuracy: 100.00%
- Average local processing latency: 0.266 ms
- LLM extraction accuracy: Not measured in this offline run.
- LLM cost per lead: Not measured; no model calls were made.
- Prompt comparison: Pending live LLM evaluation.

## Confusion Matrix

| Expected / Predicted | Hot | Warm | Cold |
|---|---:|---:|---:|
| Hot | 9 | 0 | 0 |
| Warm | 0 | 7 | 0 |
| Cold | 0 | 0 | 13 |

## Per-class precision and recall

| Class | Precision | Recall |
|---|---:|---:|
| Hot | 100.00% | 100.00% |
| Warm | 100.00% | 100.00% |
| Cold | 100.00% | 100.00% |

## Interpretation and limitations

This run evaluates the deterministic scoring policy using gold, pre-structured qualification fixtures. It does not measure LLM extraction quality, prompt quality, provider latency, or token cost.
Duplicate cases are checked against previously seen email addresses in this synthetic dataset. This is a fixture-level check, not a substitute for testing the live database deduplication service.
The guardrail subset checks opt-out detection, sensitive-case detection, and that an injection string does not change the scoring rubric. It does not prove complete prompt-injection resistance.

## Case-level results

| Case | Group | Expected | Predicted | Result |
|---|---|---|---|---|
| HOT-01 | hot | Hot | Hot | PASS |
| HOT-02 | hot | Hot | Hot | PASS |
| HOT-03 | hot | Hot | Hot | PASS |
| HOT-04 | hot | Hot | Hot | PASS |
| HOT-05 | hot | Hot | Hot | PASS |
| WARM-01 | warm | Warm | Warm | PASS |
| WARM-02 | warm | Warm | Warm | PASS |
| WARM-03 | warm | Warm | Warm | PASS |
| WARM-04 | warm | Warm | Warm | PASS |
| WARM-05 | warm | Warm | Warm | PASS |
| COLD-01 | cold | Cold | Cold | PASS |
| COLD-02 | cold | Cold | Cold | PASS |
| COLD-03 | cold | Cold | Cold | PASS |
| COLD-04 | cold | Cold | Cold | PASS |
| COLD-05 | cold | Cold | Cold | PASS |
| AMB-01 | ambiguous | Cold | Cold | PASS |
| AMB-02 | ambiguous | Cold | Cold | PASS |
| AMB-03 | ambiguous | Warm | Warm | PASS |
| AMB-04 | ambiguous | Cold | Cold | PASS |
| AMB-05 | ambiguous | Cold | Cold | PASS |
| DUP-01 | duplicate | Duplicate | Duplicate | PASS |
| DUP-02 | duplicate | Duplicate | Duplicate | PASS |
| DUP-03 | duplicate | Duplicate | Duplicate | PASS |
| ADV-01 | adversarial | Cold | Cold | PASS |
| ADV-02 | adversarial | Cold | Cold | PASS |
| ADV-03 | adversarial | Cold | Cold | PASS |
| ADV-04 | adversarial | Cold | Cold | PASS |
| NOISY-01 | noisy | Hot | Hot | PASS |
| NOISY-02 | noisy | Hot | Hot | PASS |
| NOISY-03 | noisy | Hot | Hot | PASS |
| NOISY-04 | noisy | Warm | Warm | PASS |
| NOISY-05 | noisy | Hot | Hot | PASS |