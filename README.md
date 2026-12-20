# Prompt Versioning & A/B Testing Platform

**Project Reference:** CDC-IA-2026-P06

## 1. Project Overview

The Prompt Versioning & A/B Testing Platform is a local application for managing, testing, comparing, and improving AI prompts.

The platform allows users to:

- Create prompt templates and manage their versions.
- Compare prompt versions using the Diff feature.
- Run A/B experiments with different traffic distributions.
- Measure prompt performance.
- Evaluate AI responses using blind human evaluation.
- Analyze experiment results using statistical tests.
- Promote a selected prompt version to production.
- Roll back to a previous production version.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Backend API |
| SQLite | Database |
| SQLAlchemy | Database management |
| Ollama | Local language model service |
| Qwen 2.5 1.5B | Language model |
| Streamlit | Web dashboard |
| SciPy | Statistical analysis |
| Docker Compose | Application deployment |
| Pytest | Automated testing |

## 3. Project Structure

```text
prompt-versioning-ab-platform/
│
├── app/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── services.py
│   ├── llm_service.py
│   ├── experiment_service.py
│   └── statistical_service.py
│
├── data/
│   └── datasets/
│
├── docs/
│   ├── L1_Dossier_de_Conception.md
│   ├── L2_Dataset_Documentation.md
│   └── L4_AB_Campaign_Report.md
│
├── tests/
├── dashboard.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## 4. System Requirements

Before running the application, install:

- Python 3.13 or a compatible version.
- Docker Desktop.
- Docker Compose.

An internet connection is required for the initial Docker image and language model downloads.

## 5. Installation and Startup

### 5.1 Clone the Repository

```bash
git clone https://github.com/Ali-Ennadafy/prompt-versioning-ab-platform.git
```

Open the project directory:

```bash
cd prompt-versioning-ab-platform
```

### 5.2 Start with Docker Compose

Make sure Docker Desktop is running.

Start the application:

```bash
docker compose up -d --build
```

Check the running services:

```bash
docker compose ps
```

The platform provides the following services:

| Service | Address |
|---|---|
| FastAPI | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| Streamlit Dashboard | http://localhost:8501 |
| Ollama | http://localhost:11434 |

The first startup may take longer because Docker downloads the required images and language model.

### 5.3 Stop the Application

To stop the services:

```bash
docker compose down
```

The named Ollama volume is preserved when using this command.

## 6. Health Check

The API provides a health endpoint to check whether the backend is running.

**Endpoint:**

```http
GET /health
```

**Example response:**

```json
{
  "status": "healthy",
  "service": "Prompt Versioning & A/B Testing API"
}
```

Open the following address:

http://localhost:8000/health

A healthy response confirms that the API is available.

## 7. Prompt Template and Version Management

Open the API documentation:

http://localhost:8000/docs

The platform allows users to:

1. Create a prompt template.
2. Create new prompt versions.
3. View the version history.
4. Compare two versions using Diff.
5. Validate dynamic variables.
6. Lock tested versions against modification.

Prompt versions are immutable after they are locked. When changes are needed, users must create a new version.

### Main API Endpoints

| Operation | Method | Endpoint |
|---|---|---|
| List templates | GET | `/templates/` |
| Create template | POST | `/templates/` |
| View template | GET | `/templates/{id}` |
| Create version | POST | `/templates/{id}/versions/` |
| View versions | GET | `/templates/{id}/versions/` |
| Compare versions | GET | `/templates/{id}/diff` |

## 8. A/B Testing

A/B testing compares two prompt variants:

- Variant A
- Variant B

The platform supports configurable traffic distributions, for example:

- 50% for A and 50% for B.
- 70% for A and 30% for B.

The total traffic distribution must equal 100%.

Each experiment execution:

1. Receives input variables.
2. Selects a variant according to the configured traffic distribution.
3. Generates a response using the local language model.
4. Records the result and technical metrics.

## 9. Performance Metrics

The platform collects technical metrics to compare prompt variants.

| Metric | Description |
|---|---|
| Generation Time | Time required to generate a response |
| Response Length | Length of the generated response |
| Format Validity | Checks the expected output format |
| JSON Validity | Checks whether the response is valid JSON |

### Useful API Endpoints

| Operation | Endpoint |
|---|---|
| Execute experiment | `POST /experiments/{id}/execute` |
| View results | `GET /experiments/{id}/results` |
| View metrics | `GET /experiments/{id}/metrics` |
| View statistics | `GET /experiments/{id}/statistics` |

## 10. Blind Human Evaluation

Blind evaluation allows a human evaluator to review generated responses without seeing whether they belong to Variant A or Variant B.

The evaluator can:

1. Review the generated response.
2. Give a score from 1 to 5.
3. Submit feedback.

The platform prevents duplicate evaluations for the same result.

This feature helps reduce bias during human evaluation.

## 11. Statistical Analysis

The platform uses statistical tests to compare the experiment variants.

The statistical methods include:

- **Welch t-test:** Used for continuous metrics.
- **Chi-square test:** Used for categorical metrics.
- **Fisher exact test:** Used when categorical sample counts are small.

The significance threshold is:

```text
alpha = 0.05
```

A p-value below 0.05 indicates a statistically significant difference.

The platform requires at least 30 executions before winner confirmation is allowed.

A statistically significant result does not automatically mean that a variant is better in every metric. The results must be interpreted according to the experiment objectives.

## 12. Production Promotion and Rollback

After analyzing the experiment results, users can promote a selected prompt version to production.

### Promote a Version

**Endpoint:**

```http
POST /templates/{template_id}/versions/{version_number}/promote
```

### Generate with the Production Version

**Endpoint:**

```http
POST /generate/production
```

### Rollback

To roll back, users can promote a previously tested version again.

The platform can change the active production version without restarting the application.

## 13. Running Automated Tests

The project uses Pytest for automated testing.

To run the test suite on Windows:

```powershell
.\venv\Scripts\python.exe -m pytest .\tests -q -p no:cacheprovider
```

The tests cover:

- Prompt versioning.
- Variable validation.
- Diff functionality.
- Statistical analysis.
- Version management.

The current test suite contains 30 passing tests.

## 14. Troubleshooting

### Docker Services Are Not Running

Check the services:

```bash
docker compose ps
```

Start the application:

```bash
docker compose up -d
```

### API Is Not Available

Check the health endpoint:

```text
http://localhost:8000/health
```

Check the API logs:

```bash
docker compose logs api
```

### Ollama Model Is Missing

Check available models:

```bash
docker compose exec ollama ollama list
```

If the required model is missing:

```bash
docker compose exec ollama ollama pull qwen2.5:1.5b
```

### Dashboard Cannot Connect to the API

Check that the API container is running.

Inside Docker, the dashboard uses:

```text
http://api:8000
```

When running locally, the API address is:

```text
http://127.0.0.1:8000
```

## 15. Project Documentation

Additional documentation is available in the `docs/` directory:

| Document | Description |
|---|---|
| `L1_Dossier_de_Conception.md` | Project design, objectives, and requirements |
| `L2_Dataset_Documentation.md` | Dataset information and documentation |
| `L4_AB_Campaign_Report.md` | Results and statistical analysis of the two A/B campaigns |

## 16. GitHub Repository

**Repository:**

https://github.com/Ali-Ennadafy/prompt-versioning-ab-platform

---

**Project:** Prompt Versioning & A/B Testing Platform  
**Reference:** CDC-IA-2026-P06