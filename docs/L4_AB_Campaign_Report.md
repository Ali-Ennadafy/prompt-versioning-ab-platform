# L4 – A/B Campaign Report

## 1. Objective

This report presents the results of two A/B testing campaigns conducted using the Prompt Versioning and A/B Testing Platform.

The objective is to compare prompt variants using:
- Generation time.
- Response length.
- JSON validity.
- Statistical significance.

## 2. Methodology

Two experiments were evaluated:
- Experiment 1: Customer Support.
- Experiment 4: Email Classification.

Each experiment contains 40 executions:
- Variant A: 20 executions.
- Variant B: 20 executions.

The statistical significance threshold was set to alpha = 0.05.

Statistical methods:
- Welch t-test for continuous metrics.
- Chi-square test for categorical JSON validity.

The platform requires at least 30 executions before a winner can be considered for confirmation.

## 3. Experiment 1 – Customer Support

Total executions: 40

| Metric | Variant A | Variant B | p-value | Result |
|---|---:|---:|---:|---|
| Generation time (ms) | 39482.4975 | 10369.709 | 0.3500 | Not significant |
| Response length | 455.9 | 567.75 | 0.2109 | Not significant |

Format validity: Insufficient data.
JSON validity: No valid observations.

### Interpretation

No statistically significant difference was detected between the two variants for generation time or response length because both p-values are greater than 0.05.

This does not prove that the variants are equivalent.

## 4. Experiment 4 – Email Classification

Total executions: 40

| Metric | Variant A | Variant B | p-value | Result |
|---|---:|---:|---:|---|
| JSON validity | 0/20 valid | 20/20 valid | 2.5396e-10 | Significant |
| Generation time (ms) | 3734.393 | 5055.905 | 0.0089 | Significant |
| Response length | 216.45 | 178.5 | 0.0898 | Not significant |

Format validity: Insufficient data.

### Interpretation

Variant B achieved 100% JSON validity, while Variant A achieved 0%.

The Chi-square test detected a statistically significant difference in JSON validity.

Variant A was faster than Variant B. The Welch t-test also detected a statistically significant difference in generation time.

No statistically significant difference was detected in response length.

### Conclusion

Variant B is more suitable when valid JSON output is the main priority.

Variant A is faster and may be preferred when generation time is the main priority.

There is no single overall winner across all metrics.

## 5. Comparison of Campaigns

| Experiment | Executions | Significant result |
|---|---:|---|
| Experiment 1 – Customer Support | 40 | No significant difference detected in the tested continuous metrics |
| Experiment 4 – Email Classification | 40 | Significant differences in JSON validity and generation time |

The two campaigns demonstrate both possible outcomes: a campaign without detected statistical significance and a campaign with statistically significant differences.

## 6. Acceptance and Validation

- Experiment 1 contains 40 executions.
- Experiment 4 contains 40 executions.
- Each experiment contains 20 executions per variant.
- Total campaign executions: 80.
- Minimum execution requirement: 30 per experiment.
- Both experiments are eligible for statistical decision-making.
- Experiment 1 provides a non-significant result.
- Experiment 4 provides a significant result.

## 7. Limitations

- The experiments use a limited number of executions.
- Statistical significance does not automatically mean practical superiority.
- Some format validity metrics returned insufficient data.
- Experiment 1 did not provide valid JSON observations for JSON validity testing.
- Results are specific to the tested prompts, datasets, and local model configuration.

## 8. Final Conclusion

The two A/B campaigns demonstrate that the platform can distribute traffic between prompt variants, collect technical metrics, and perform statistical analysis.

The results show how statistical testing can help identify differences between prompt versions and support evidence-based decisions before production promotion.
