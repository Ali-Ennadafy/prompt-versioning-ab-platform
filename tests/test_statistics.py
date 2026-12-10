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

def test_winner_confirmation_blocked_below_30_executions(client, db_session):
    from app import models

    template = models.PromptTemplate(
        name="REC02 Test Template",
        description="Temporary test template"
    )
    db_session.add(template)
    db_session.flush()

    version_a = models.PromptVersion(
        template_id=template.id,
        version_number=1,
        prompt_text="Prompt A",
        variables="{}",
        author="test",
        commit_message="Test version A"
    )

    version_b = models.PromptVersion(
        template_id=template.id,
        version_number=2,
        prompt_text="Prompt B",
        variables="{}",
        author="test",
        commit_message="Test version B"
    )

    db_session.add_all([version_a, version_b])
    db_session.flush()

    experiment = models.Experiment(
        name="REC-02 Small Sample Test",
        description="Verify winner gate below 30 executions",
        status="running"
    )
    db_session.add(experiment)
    db_session.flush()

    variant_a = models.ExperimentVariant(
        experiment_id=experiment.id,
        prompt_version_id=version_a.id,
        variant_key="A",
        traffic_percentage=50
    )

    variant_b = models.ExperimentVariant(
        experiment_id=experiment.id,
        prompt_version_id=version_b.id,
        variant_key="B",
        traffic_percentage=50
    )

    db_session.add_all([variant_a, variant_b])
    db_session.flush()

    results = []

    for i in range(6):
        variant = variant_a if i % 2 == 0 else variant_b

        results.append(
            models.ExperimentResult(
                experiment_id=experiment.id,
                variant_id=variant.id,
                input_text=f"Test input {i}",
                generated_response=f"Test response {i}",
                model="test-model",
                generation_time_ms=100.0 + i,
                response_length=20 + i * i,
                format_valid=True,
                json_valid=True
            )
        )

    db_session.add_all(results)
    db_session.commit()

    response = client.get(
        f"/experiments/{experiment.id}/statistics"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_executions"] == 6
    assert data["minimum_executions_required"] == 30
    assert data["winner_confirmation_allowed"] is False
    assert data["decision_status"] == "Insufficient data"

