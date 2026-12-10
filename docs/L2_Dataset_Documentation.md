# L2 – Dataset Documentation

## 1. Introduction

This document describes the datasets prepared for the Prompt Versioning & A/B Testing Platform.

The datasets will be used to evaluate prompt versions under reproducible conditions.

## 2. Customer Support Dataset

**File:** `data/datasets/customer_support_dataset.csv`

**Number of examples:** 40

| Column | Description |
|---|---|
| `case_id` | Unique identifier for each example |
| `customer_name` | Name of the customer |
| `message` | Customer's support request |

**Purpose:** Evaluate how different prompt versions generate customer support responses.

## 3. Email Classification Dataset

**File:** `data/datasets/email_classification_dataset.csv`

**Number of examples:** 40

| Column | Description |
|---|---|
| `case_id` | Unique identifier for each example |
| `email_text` | Content of the email to classify |
| `expected_category` | Expected classification label |

**Expected categories:**
- Complaint
- Refund Request
- Technical Support
- General Inquiry

Each category contains 10 examples.

**Purpose:** Evaluate the classification accuracy of different prompt versions.

## 4. Data Quality Validation

The datasets were validated using `validate_datasets.py`.

Validation checks include:
- Minimum of 40 examples per dataset.
- Required columns are present.
- No missing required values.
- No duplicate case IDs.
- No duplicate input texts.
- Valid and balanced categories for Email Classification.

## 5. Reproducibility

Each example has a stable `case_id`, allowing the same input examples to be reused across different prompt versions and A/B experiments.

The datasets are stored locally in CSV format.

## 6. Known Limitations

- Customer Support examples do not currently contain reference answers or human evaluation scores.
- Email Classification labels represent expected categories, but do not guarantee that an LLM will always produce the correct classification.
- Dataset quality depends on the accuracy and representativeness of the prepared examples.

## 7. Conclusion

Two datasets containing 80 examples in total have been prepared and validated for the initial evaluation phase of the platform.