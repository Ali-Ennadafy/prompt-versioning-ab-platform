from app.database import SessionLocal
from app import models
from app.experiment_service import select_variant


db = SessionLocal()

try:
    experiment = db.query(models.Experiment).filter(
        models.Experiment.id == 2
    ).first()

    if experiment is None:
        raise ValueError("Experiment not found.")

    counts = {"A": 0, "B": 0}

    for _ in range(40):
        variant = select_variant(
            db=db,
            experiment_id=experiment.id,
            variants=experiment.variants
        )

        counts[variant.variant_key] += 1

        # Temporary result so the next selection
        # can see the updated traffic distribution.
        test_result = models.ExperimentResult(
            experiment_id=experiment.id,
            variant_id=variant.id,
            input_text="traffic-test",
            generated_response="test",
            model="test",
            generation_time_ms=0,
            response_length=0,
            format_valid=None
        )

        db.add(test_result)
        db.flush()

    print("Traffic distribution after 40 new selections:")
    print("Variant A:", counts["A"])
    print("Variant B:", counts["B"])

    print("A percentage:", counts["A"] / 40 * 100, "%")
    print("B percentage:", counts["B"] / 40 * 100, "%")

finally:
    # Remove all temporary test records.
    db.rollback()
    db.close()