from scipy import stats
from sqlalchemy.orm import Session
from . import models


ALPHA = 0.05


def compare_categorical(group_a, group_b, metric_name):
    groups = [group_a, group_b]

    counts = []
    for values in groups:
        valid = sum(value is True for value in values)
        invalid = sum(value is False for value in values)
        counts.append([valid, invalid])

    if any(sum(row) == 0 for row in counts):
        return {
            "metric": metric_name,
            "method": None,
            "p_value": None,
            "significant": None,
            "message": "Insufficient data."
        }

    table = counts

    if any(value is None for row in table for value in row):
        return {
            "metric": metric_name,
            "method": None,
            "p_value": None,
            "significant": None,
            "message": "Invalid contingency table."
        }

    if min(sum(row) for row in table) == 0:
        return {
            "metric": metric_name,
            "method": None,
            "p_value": None,
            "significant": None,
            "message": "Insufficient data."
        }

    if sum(table[0]) == 0 or sum(table[1]) == 0:
        return {
            "metric": metric_name,
            "method": None,
            "p_value": None,
            "significant": None,
            "message": "Insufficient data."
        }

    if sum(table[0][0] for _ in [0]) + sum(table[1][0] for _ in [0]) == 0:
        return {
            "metric": metric_name,
            "method": None,
            "p_value": None,
            "significant": None,
            "message": "No valid observations."
        }

    if sum(row[0] for row in table) == 0 or sum(row[1] for row in table) == 0:
        return {
            "metric": metric_name,
            "method": None,
            "p_value": None,
            "significant": None,
            "message": "No variation between outcomes."
        }

    chi2, p_value, _, expected = stats.chi2_contingency(
        table, correction=False
    )

    if (expected < 5).any():
        _, p_value = stats.fisher_exact(table)
        method = "Fisher exact test"
    else:
        method = "Chi-square test"

    return {
        "metric": metric_name,
        "method": method,
        "counts": {
            "A": {"valid": counts[0][0], "invalid": counts[0][1]},
            "B": {"valid": counts[1][0], "invalid": counts[1][1]}
        },
        "p_value": float(p_value),
        "alpha": ALPHA,
        "significant": bool(p_value < ALPHA),
        "message": (
            "Statistically significant difference."
            if p_value < ALPHA
            else "No statistically significant difference detected."
        )
    }


def compare_continuous(group_a, group_b, metric_name):
    if len(group_a) < 2 or len(group_b) < 2:
        return {
            "metric": metric_name,
            "method": "Welch t-test",
            "sample_size": {"A": len(group_a), "B": len(group_b)},
            "p_value": None,
            "significant": None,
            "message": "At least two observations per variant are required."
        }

    result = stats.ttest_ind(group_a, group_b, equal_var=False)

    return {
        "metric": metric_name,
        "method": "Welch t-test",
        "sample_size": {"A": len(group_a), "B": len(group_b)},
        "mean": {
            "A": float(sum(group_a) / len(group_a)),
            "B": float(sum(group_b) / len(group_b))
        },
        "p_value": float(result.pvalue),
        "alpha": ALPHA,
        "significant": bool(result.pvalue < ALPHA),
        "message": (
            "Statistically significant difference."
            if result.pvalue < ALPHA
            else "No statistically significant difference detected."
        )
    }


def analyze_experiment(db: Session, experiment_id: int):
    variants = db.query(models.ExperimentVariant).filter(
        models.ExperimentVariant.experiment_id == experiment_id
    ).all()

    if len(variants) != 2:
        return None

    variant_map = {variant.variant_key: variant.id for variant in variants}

    if set(variant_map) != {"A", "B"}:
        return None

    results = db.query(models.ExperimentResult).filter(
        models.ExperimentResult.experiment_id == experiment_id
    ).all()

    grouped = {
        key: [result for result in results if result.variant_id == variant_id]
        for key, variant_id in variant_map.items()
    }

    output = {
        "experiment_id": experiment_id,
        "total_executions": len(results),
        "tests": {}
    }

    for field in ["format_valid", "json_valid"]:
        values_a = [
            getattr(result, field) for result in grouped["A"]
            if getattr(result, field) is not None
        ]
        values_b = [
            getattr(result, field) for result in grouped["B"]
            if getattr(result, field) is not None
        ]
        output["tests"][field] = compare_categorical(
            values_a, values_b, field
        )

    for field in ["generation_time_ms", "response_length"]:
        values_a = [getattr(result, field) for result in grouped["A"]]
        values_b = [getattr(result, field) for result in grouped["B"]]
        output["tests"][field] = compare_continuous(
            values_a, values_b, field
        )

    return output
