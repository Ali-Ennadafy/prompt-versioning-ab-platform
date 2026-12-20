from app import models


def test_blind_evaluation_shuffles_results(
    client,
    db_session,
    monkeypatch
):
    experiment = models.Experiment(
        name="Blind Evaluation Test"
    )

    db_session.add(experiment)
    db_session.commit()
    db_session.refresh(experiment)

    shuffle_called = []

    def fake_shuffle(results):
        shuffle_called.append(True)

    monkeypatch.setattr(
        "app.main.random.shuffle",
        fake_shuffle
    )

    response = client.get(
        f"/experiments/{experiment.id}/blind-evaluation"
    )

    assert response.status_code == 200
    assert response.json() == []
    assert shuffle_called == [True]
