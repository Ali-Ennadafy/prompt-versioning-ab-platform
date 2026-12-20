# L7 – Final Project Report

## Prompt Versioning & A/B Testing Platform

**Project Reference:** CDC-IA-2026-P06  
**Institution:** CMC  
**Project Supervisor:** Omar Kella  
**Project Team:** Ali Ennadafy and Isaac Smith

---

## 1. Project Overview

The Prompt Versioning & A/B Testing Platform is a local platform designed to manage, test, compare, and improve Large Language Model (LLM) prompts.

The platform helps users create prompt versions, compare their results through A/B testing, measure performance, collect human feedback, and analyze results statistically.

It uses a local language model through Ollama and provides an API and a web dashboard.

## 2. Project Objectives

The main objectives are:

- Create and manage prompt templates and versions.
- Keep a history of prompt modifications.
- Compare prompt versions using A/B testing.
- Distribute requests according to configured traffic ratios.
- Measure generation time, response length, and format validity.
- Collect human evaluations through blind evaluation.
- Use statistical tests to analyze experiment results.
- Promote or roll back a prompt version without restarting the application.
- Provide a local deployment using Docker.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Backend API |
| SQLite | Local database |
| SQLAlchemy | Database management |
| Pydantic | Data validation |
| Ollama | Local LLM execution |
| Qwen 2.5 1.5B | Language model |
| Streamlit | Web dashboard |
| SciPy | Statistical analysis |
| Pytest | Automated testing |
| Docker Compose | Local deployment |

## 4. System Architecture

The platform contains the following main components:

1. **Prompt Registry:** Stores prompt templates and their versions.
2. **Version Management:** Creates versions, validates variables, compares versions, and protects locked versions from modification.
3. **A/B Testing Engine:** Selects prompt variants according to configured traffic ratios.
4. **LLM Service:** Sends prompts to the local Ollama model.
5. **Metrics Service:** Collects technical performance measurements.
6. **Blind Evaluation:** Allows human reviewers to evaluate responses without seeing the prompt variant.
7. **Statistical Engine:** Analyzes experiment results.
8. **Production Management:** Promotes a version and allows rollback by promoting a previous version.
9. **Streamlit Dashboard:** Provides a graphical interface for platform operations.

## 5. Implemented Features

### 5.1 Prompt Versioning

The platform supports:

- Creating prompt templates.
- Creating successive prompt versions.
- Validating dynamic variables.
- Viewing version history.
- Comparing versions using Diff.
- Protecting locked versions against modification.

A locked version cannot be modified through the update endpoint.

### 5.2 A/B Testing

The platform supports two prompt variants, A and B.

It distributes requests according to configured traffic ratios.

The traffic selection mechanism uses weighted traffic deficits to help maintain the configured distribution.

Two main experiments were used for the final evaluation:

- Experiment 1: Customer Support.
- Experiment 4: Email Classification.

### 5.3 Automatic Metrics

The platform collects technical measurements, including:

- Generation time.
- Response length.
- Format validity.
- JSON validity when applicable.

These metrics help compare prompt versions using measurable results.

### 5.4 Blind Human Evaluation

The blind evaluation feature hides the variant identity from the reviewer.

Reviewers can submit a score and feedback for a response.

The platform prevents duplicate evaluations for the same result.

### 5.5 Statistical Analysis

The statistical engine uses:

- Chi-square test for categorical metrics.
- Fisher's exact test when expected frequencies are small.
- Welch's t-test for continuous metrics.

The significance threshold is:

**Alpha = 0.05**

The platform also requires at least 30 executions before allowing a statistical decision to be considered eligible.

### 5.6 Production Promotion and Rollback

The platform allows a prompt version to be promoted to production.

A previous version can be restored by promoting it again.

The production endpoint uses the active production version without requiring an application restart.

## 6. Datasets

Two datasets were prepared and validated.

| Dataset | Number of examples | Purpose |
|---|---:|---|
| Customer Support | 40 | Evaluate customer support responses |
| Email Classification | 40 | Evaluate email classification |
| **Total** | **80** | |

The Email Classification dataset contains four categories:

- Complaint
- Refund Request
- Technical Support
- General Inquiry

Each category contains 10 examples.

The validation process checks required columns, missing values, duplicate identifiers, duplicate input texts, and category balance.

The Product FAQ use case is also represented in the prompt template catalogue.

## 7. A/B Campaign Results

### 7.1 Experiment 1 – Customer Support

**Total executions:** 40  
**Variant A:** 20 executions  
**Variant B:** 20 executions

| Metric | Variant A | Variant B | p-value |
|---|---:|---:|---:|
| Mean generation time | 39482.50 ms | 10369.71 ms | 0.3500 |
| Mean response length | 455.90 | 567.75 | 0.2109 |

**Conclusion:**

No statistically significant difference was detected for the reported metrics because the p-values were greater than 0.05.

This does not prove that both variants are equivalent.

### 7.2 Experiment 4 – Email Classification

**Total executions:** 40  
**Variant A:** 20 executions  
**Variant B:** 20 executions

| Metric | Variant A | Variant B | p-value |
|---|---:|---:|---:|
| JSON validity | 0% | 100% | 2.5396 × 10⁻¹⁰ |
| Mean generation time | 3734.39 ms | 5055.91 ms | 0.0089 |
| Mean response length | 216.45 | 178.50 | 0.0898 |

**Conclusion:**

Variant B achieved better JSON compliance, with a statistically significant difference.

Variant A was faster, and the generation-time difference was also statistically significant.

The response-length difference was not statistically significant.

There is no single overall winner for every metric. The preferred variant depends on the application's priorities.

## 8. Automated Testing

The project test suite was executed successfully.

**Latest test result:**

- 30 tests passed.
- 0 tests failed.
- Execution time: 1.19 seconds.
- 1 deprecation warning related to Starlette and httpx.

The warning did not prevent the tests from passing.

## 9. Docker Deployment

The platform was configured with Docker Compose.

The main services are:

- API
- Streamlit Dashboard
- Ollama
- Ollama Model Initialization

The following deployment checks were performed:

- API health endpoint returned a healthy status.
- Dashboard returned HTTP 200.
- Qwen 2.5 1.5B was available in Ollama.
- A test generation request returned a response.

A separate copy of the project was also started with a new Docker Compose project and a new Ollama volume.

The API, dashboard, model initialization, and test generation were verified in this separate environment.

**Deployment limitation:** Some Docker image layers were cached during this test. Therefore, this test does not prove installation on a completely clean workstation.

## 10. Known Limitations

The project has some limitations:

- The experiments use a limited number of executions.
- Statistical significance does not automatically mean practical superiority.
- Customer Support examples do not contain reference answers.
- Some format metrics did not provide sufficient valid observations in the reported campaigns.
- Results depend on the selected prompts, datasets, and local language model.
- A completely clean workstation deployment has not yet been independently verified.
- Human evaluation was performed on a reviewed subset, not necessarily on every experiment execution.

## 11. Final Conclusion

The Prompt Versioning & A/B Testing Platform provides a local environment for managing prompt versions and evaluating their performance.

The project combines prompt versioning, A/B traffic routing, automatic metrics, blind human evaluation, statistical analysis, production promotion, and Docker deployment.

The two evaluation campaigns produced different results:

- Customer Support showed no statistically significant difference for the reported metrics.
- Email Classification showed a significant improvement in JSON validity for Variant B, while Variant A was faster.

The project demonstrates how systematic testing and statistical analysis can help make prompt selection more objective.

## 12. Final Demonstration Plan

The final presentation will include a practical demonstration:

1. Open the platform dashboard.
2. Show the available prompt templates and versions.
3. Open an A/B experiment.
4. Display the experiment results and metrics.
5. Open the blind evaluation interface.
6. Evaluate a response without seeing its variant identity.
7. Submit the evaluation score and feedback.
8. Show the saved evaluation.
9. Display the statistical results.
10. Demonstrate production promotion or rollback.

The live blind evaluation is an important part of the final demonstration.