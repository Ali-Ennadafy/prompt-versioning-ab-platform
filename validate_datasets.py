import csv
from pathlib import Path


DATASETS = {
    "Customer Support": Path("data/datasets/customer_support_dataset.csv"),
    "Email Classification": Path("data/datasets/email_classification_dataset.csv"),
}

MIN_ROWS = 40

REQUIRED_COLUMNS = {
    "Customer Support": {"case_id", "customer_name", "message"},
    "Email Classification": {"case_id", "email_text", "expected_category"},
}

TEXT_COLUMNS = {
    "email_text",
    "customer_message",
    "input_text",
    "message",
}

EMAIL_CATEGORIES = {
    "Complaint",
    "Refund Request",
    "Technical Support",
    "General Inquiry",
}


def validate_dataset(name, file_path):

    print(f"\n{'=' * 50}")
    print(f"Validating: {name}")
    print(f"{'=' * 50}")

    if not file_path.exists():
        print(f"ERROR: File not found: {file_path}")
        return

    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        columns = set(reader.fieldnames or [])

        print("Columns:", columns)

        missing_columns = REQUIRED_COLUMNS[name] - columns
        text_column = next(
            (column for column in TEXT_COLUMNS if column in columns),
            None
        )

        if missing_columns:
            print("ERROR: Missing columns:", missing_columns)
            return

        if text_column is None:
            print("ERROR: No valid text column found.")
            return

        rows = list(reader)

    print("Total rows:", len(rows))

    # Check minimum number of examples
    if len(rows) >= MIN_ROWS:
        print("PASS: Minimum 40 examples.")
    else:
        print("FAIL: Less than 40 examples.")

    # Check missing values
    missing_values = 0

    for row in rows:
        for column in REQUIRED_COLUMNS[name]:
            if not (row.get(column) or "").strip():
                missing_values += 1

    if missing_values == 0:
        print("PASS: No missing required values.")
    else:
        print("FAIL: Missing required values:", missing_values)

    # Check duplicate IDs
    ids = [row["case_id"].strip() for row in rows]
    duplicate_ids = len(ids) - len(set(ids))

    if duplicate_ids == 0:
        print("PASS: No duplicate case IDs.")
    else:
        print("FAIL: Duplicate case IDs:", duplicate_ids)

    # Check duplicate input texts
    texts = [
        (row.get(text_column) or "").strip().lower()
        for row in rows
    ]

    duplicate_texts = len(texts) - len(set(texts))

    if duplicate_texts == 0:
        print("PASS: No duplicate input texts.")
    else:
        print("WARNING: Duplicate input texts:", duplicate_texts)

    # Check email classification labels
    if name == "Email Classification":
        labels = {
            (row.get("expected_category") or "").strip()
            for row in rows
        }

        invalid_labels = labels - EMAIL_CATEGORIES

        if invalid_labels:
            print("FAIL: Invalid categories:", invalid_labels)
        else:
            print("PASS: All categories are valid.")

    if "expected_category" in columns:
        print("\nCategory distribution:")

        categories = {}

        for row in rows:
            category = row["expected_category"].strip()
            categories[category] = categories.get(category, 0) + 1

        for category, count in sorted(categories.items()):
            print(f"  {category}: {count}")
    else:
        print("\nCategory distribution: Not applicable")


def main():
    for name, file_path in DATASETS.items():
        validate_dataset(name, file_path)


if __name__ == "__main__":
    main()