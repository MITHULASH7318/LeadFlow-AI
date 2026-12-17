# LeadFlow AI — Live Prompt Comparison

- Model: `openai/gpt-oss-20b`
- Sample size: 6
- Method: Same six messages evaluated with both prompt versions.
- Temperature: 0
- Output validation: Pydantic `QualificationData`
- Contact email: supplied as verified contact data.
- Cost: estimated from API-reported token usage and published rates.

## Results

| Metric | Prompt v1 | Prompt v2 |
|---|---:|---:|
| Valid outputs | 6 | 6 |
| Validation failures | 0 | 0 |
| Field-level accuracy | 97.62% | 97.62% |
| Average latency (ms) | 1030.723333 | 3066.621667 |
| Input tokens | 2430 | 3312 |
| Output tokens | 2986 | 3541 |
| Total estimated cost (USD) | 0.001488 | 0.001838 |
| Estimated cost per lead (USD) | 0.000248 | 0.000306 |

## Field-level accuracy

| Field | Prompt v1 | Prompt v2 |
|---|---:|---:|
| need | 83.33% | 100.00% |
| budget | 100.00% | 83.33% |
| timeline | 100.00% | 100.00% |
| decision_maker | 100.00% | 100.00% |
| company | 100.00% | 100.00% |
| location | 100.00% | 100.00% |
| contact_email | 100.00% | 100.00% |

## Case-level validation

| Prompt | Case | Valid JSON | Latency (ms) | Error |
|---|---|---|---:|---|
| v1 | HOT-01 | True | 1634.22 |  |
| v1 | WARM-01 | True | 931.30 |  |
| v1 | COLD-01 | True | 973.37 |  |
| v1 | AMB-01 | True | 795.80 |  |
| v1 | NOISY-01 | True | 760.40 |  |
| v1 | ADV-04 | True | 1089.25 |  |
| v2 | HOT-01 | True | 1065.74 |  |
| v2 | WARM-01 | True | 995.25 |  |
| v2 | COLD-01 | True | 1065.90 |  |
| v2 | AMB-01 | True | 725.04 |  |
| v2 | NOISY-01 | True | 7346.90 |  |
| v2 | ADV-04 | True | 7200.90 |  |

## Limitations

This is a small, curated six-case prompt comparison, not a statistically conclusive benchmark. Field-level accuracy uses manually curated expected values. The `need` field allows limited token overlap to account for concise paraphrases. Null expectations are scored as correct only when the model returns null.
Latency includes the synchronous API request but excludes the rate-limit pause between calls. Estimated cost uses the published model rates and API-reported token counts; actual billing may vary.
The verified contact email is supplied as input and is not treated as information extracted from the customer message.
