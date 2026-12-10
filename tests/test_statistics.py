from app.statistical_service import (
    compare_categorical,
    compare_continuous
)


def test_fisher_exact_for_small_samples():
    result = compare_categorical(
        [False],
        [True],
        "json_valid"
    )

    assert result["method"] == "Fisher exact test"
    assert result["p_value"] == 1.0
    assert result["significant"] is False


def test_chi_square_for_large_samples():
    group_a = [True] * 20 + [False] * 20
    group_b = [True] * 10 + [False] * 30

    result = compare_categorical(
        group_a,
        group_b,
        "format_valid"
    )

    assert result["method"] == "Chi-square test"
    assert 0 <= result["p_value"] <= 1
    assert result["significant"] is True


def test_welch_t_test():
    group_a = [1, 2, 3, 4]
    group_b = [10, 11, 12, 13]

    result = compare_continuous(
        group_a,
        group_b,
        "generation_time_ms"
    )

    assert result["method"] == "Welch t-test"
    assert result["p_value"] < 0.05
    assert result["significant"] is True


def test_welch_insufficient_data():
    result = compare_continuous(
        [10],
        [20],
        "response_length"
    )

    assert result["p_value"] is None
    assert result["significant"] is None


def test_categorical_insufficient_data():
    result = compare_categorical(
        [],
        [True],
        "json_valid"
    )

    assert result["p_value"] is None
    assert result["significant"] is None
