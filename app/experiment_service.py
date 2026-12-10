
import random
import time
import json
from sqlalchemy import func

from sqlalchemy.orm import Session
from . import models, llm_service, services, format_validator

def select_variant(db: Session, experiment_id: int, variants):
    """
    Select the variant with the largest traffic deficit
    compared to its configured traffic percentage.
    """

    if not variants:
        raise ValueError("Experiment has no variants.")

    if len(variants) != 2:
        raise ValueError(
            "Experiment must contain exactly two variants."
        )

    variant_keys = {
        variant.variant_key for variant in variants
    }

    if variant_keys != {"A", "B"}:
        raise ValueError(
            "Experiment must contain variants A and B."
        )

    total_percentage = sum(
        variant.traffic_percentage
        for variant in variants
    )

    if abs(total_percentage - 100.0) > 0.0001:
        raise ValueError(
            "Traffic percentages must total 100%."
        )

    total_requests = db.query(
        func.count(models.ExperimentResult.id)
    ).filter(
        models.ExperimentResult.experiment_id == experiment_id
    ).scalar()

    total_requests = total_requests or 0

    if total_requests == 0:
        return max(
            variants,
            key=lambda v: v.traffic_percentage
        )

    traffic_counts = {}

    for variant in variants:
        count = db.query(
            func.count(models.ExperimentResult.id)
        ).filter(
            models.ExperimentResult.experiment_id == experiment_id,
            models.ExperimentResult.variant_id == variant.id
        ).scalar()

        traffic_counts[variant.id] = count or 0

    deficits = {}

    for variant in variants:
        expected_count = (
            total_requests * variant.traffic_percentage / 100
        )

        actual_count = traffic_counts[variant.id]

        deficits[variant.id] = expected_count - actual_count

    return max(
        variants,
        key=lambda v: deficits[v.id]
    )
    
def execute_experiment(
    db: Session,
    experiment_id: int,
    variables: dict
):
    # 1. Find the experiment
    experiment = db.query(models.Experiment).filter(
        models.Experiment.id == experiment_id
    ).first()

    if experiment is None:
        raise ValueError("Experiment not found.")

    if experiment.status not in ["draft", "running"]:
        raise ValueError("Experiment is not active.")

    # 2. Select a variant
    variant = select_variant(
    db=db,
    experiment_id=experiment.id,
    variants=experiment.variants
)

    # 3. Get the selected prompt version
    version = variant.prompt_version

    # 4. Validate required variables
    required_variables = services.extract_variables(
        version.prompt_text
    )

    if set(required_variables) != set(variables.keys()):
        raise ValueError(
            f"Required variables: {required_variables}. "
            f"Provided variables: {list(variables.keys())}"
        )

    # 5. Replace dynamic variables
    final_prompt = version.prompt_text

    for variable, value in variables.items():
        final_prompt = final_prompt.replace(
            "{" + variable + "}",
            value
        )

    # Safety check: no unresolved variables
    remaining_variables = services.extract_variables(final_prompt)

    if remaining_variables:
        raise ValueError(
            f"Unresolved variables: {remaining_variables}"
        )

    # 6. Lock the version when it receives experiment traffic
    version.is_locked = True
    db.commit()

    # 7. Generate response using local LLM
    start_time = time.perf_counter()

    generated_text = llm_service.generate_response(
        final_prompt
    )

    generation_time_ms = (
        time.perf_counter() - start_time
    ) * 1000
    
    # 8. Validate generated response format
    format_valid = format_validator.validate_response_format(
        prompt_text=version.prompt_text,
        response=generated_text
    )
    
    json_valid = format_validator.validate_json_syntax(
        response=generated_text
    )

    # 8. Save execution result
    result = models.ExperimentResult(
        experiment_id=experiment.id,
        variant_id=variant.id,
        input_text=json.dumps(
            variables,
            ensure_ascii=False
        ),
        generated_response=generated_text,
        model=llm_service.MODEL_NAME,
        generation_time_ms=round(generation_time_ms, 2),
        response_length=len(generated_text),
        format_valid=format_valid,
        json_valid=json_valid
    )

    db.add(result)
    db.commit()
    db.refresh(result)

    # 9. Return execution details
    return {
        "experiment_id": experiment.id,
        "variant": variant.variant_key,
        "prompt_version_id": version.id,
        "response": generated_text,
        "model": llm_service.MODEL_NAME,
        "generation_time_ms": round(generation_time_ms, 2),
        "response_length": len(generated_text),
        "result_id": result.id,
        "format_valid": format_valid,
        "json_valid": json_valid
    }