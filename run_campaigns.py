import csv
import json
import sqlite3
import time
import urllib.request
import urllib.error

DB_PATH = "data/prompt_registry.db"
API_URL = "http://127.0.0.1:8000"
TARGET = 40


def get_results(experiment_id):
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            """
            SELECT input_text
            FROM experiment_results
            WHERE experiment_id = ?
            """,
            (experiment_id,)
        ).fetchall()

        counts = conn.execute(
            """
            SELECT v.variant_key, COUNT(r.id)
            FROM experiment_variants v
            LEFT JOIN experiment_results r
                ON r.variant_id = v.id
            WHERE v.experiment_id = ?
            GROUP BY v.id
            """,
            (experiment_id,)
        ).fetchall()

    used = {row[0] for row in rows}
    total = len(rows)
    return used, total, counts


def execute(experiment_id, variables):
    body = json.dumps(
        {"variables": variables},
        ensure_ascii=False
    ).encode("utf-8")

    request = urllib.request.Request(
        f"{API_URL}/experiments/{experiment_id}/execute",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=600) as response:
        return json.loads(response.read().decode("utf-8"))


def run_campaign(experiment_id, dataset_path, variable_builder):
    used, total, _ = get_results(experiment_id)

    if total > TARGET:
        raise RuntimeError(
            f"Experiment {experiment_id} already exceeds {TARGET}."
        )

    remaining = TARGET - total

    print(f"\nExperiment {experiment_id}")
    print(f"Existing: {total} | Remaining: {remaining}")

    if remaining == 0:
        print("Already completed.")
        return

    with open(dataset_path, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    completed = 0

    for row in rows:
        if completed >= remaining:
            break

        variables = variable_builder(row)
        input_text = json.dumps(variables, ensure_ascii=False)

        if input_text in used:
            continue

        try:
            result = execute(experiment_id, variables)

            if not result.get("result_id"):
                raise RuntimeError("API returned no result_id.")

            used.add(input_text)
            completed += 1

            print(
                f"[{completed}/{remaining}] "
                f"Variant {result['variant']} | "
                f"Result ID {result['result_id']} | "
                f"{result['generation_time_ms']} ms",
                flush=True
            )

        except Exception as error:
            print(f"\nSTOPPED: {error}")
            raise

        time.sleep(0.3)

    _, final_total, counts = get_results(experiment_id)

    print(f"\nFinal total: {final_total}/{TARGET}")
    print("Variant counts:", counts)

    if final_total != TARGET:
        raise RuntimeError(
            f"Not enough unique dataset rows. Total: {final_total}"
        )


if __name__ == "__main__":
    run_campaign(
        1,
        "data/datasets/customer_support_dataset.csv",
        lambda row: {
            "customer_name": row["customer_name"],
            "message": row["message"]
        }
    )

    run_campaign(
        4,
        "data/datasets/email_classification_dataset.csv",
        lambda row: {
            "email_text": row["email_text"]
        }
    )

    print("\nBoth campaigns completed.")
