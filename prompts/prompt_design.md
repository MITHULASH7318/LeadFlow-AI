## Targeted Regression — 17 December 2026

After selecting Prompt v1, two previously failing cases
were rerun against the updated prompt.

- AMB-01: 7/7 fields correct.
- NOISY-01: 7/7 fields correct.
- Combined targeted field checks: 14/14 correct.
- Ambiguous business need correctly returned as null.
- Informal "$6k" budget correctly extracted as 6000.
- Both outputs passed Pydantic validation.

The targeted regression confirms that the two identified
failure cases are resolved. This is a small regression
check, not proof of general extraction accuracy.

## Next improvement

Expand the regression dataset with additional ambiguous
messages, informal budget expressions and noisy inputs.

## Limitation

The live comparison used six curated cases per prompt.
Results are not statistically representative of production
traffic. Provider latency and estimated token costs may vary.