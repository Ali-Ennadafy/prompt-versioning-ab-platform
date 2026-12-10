
import time

from typing import List

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from . import (
    models,
    schemas,
    services,
    llm_service,
    experiment_service,
    statistical_service
)
from .database import engine, get_db


# Create database tables
models.Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Prompt Versioning & A/B Testing API",
    description="Prompt management and versioning platform",
    version="1.0.0"
)


# ==========================================
# PROMPT TEMPLATES
# ==========================================

@app.post(
    "/templates/",
    response_model=schemas.PromptTemplateResponse,
    status_code=status.HTTP_201_CREATED
)
def create_template(
    template_in: schemas.PromptTemplateCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(models.PromptTemplate).filter(
        models.PromptTemplate.name == template_in.name
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="A template with this name already exists."
        )

    variables = services.extract_variables(
        template_in.initial_prompt_text
    )

    new_template = models.PromptTemplate(
        name=template_in.name,
        description=template_in.description
    )

    first_version = models.PromptVersion(
        version_number=1,
        prompt_text=template_in.initial_prompt_text,
        variables=",".join(variables),
        author=template_in.author,
        commit_message=template_in.commit_message,
        is_production=True
    )

    new_template.versions.append(first_version)

    try:
        db.add(new_template)
        db.commit()
        db.refresh(new_template)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Template already exists."
        )

    return new_template


@app.get(
    "/templates/",
    response_model=List[schemas.PromptTemplateResponse]
)
def list_templates(db: Session = Depends(get_db)):
    return db.query(models.PromptTemplate).all()


@app.get(
    "/templates/{template_id}",
    response_model=schemas.PromptTemplateResponse
)
def get_template(
    template_id: int,
    db: Session = Depends(get_db)
):
    template = db.query(models.PromptTemplate).filter(
        models.PromptTemplate.id == template_id
    ).first()

    if not template:
        raise HTTPException(
            status_code=404,
            detail="Template not found."
        )

    return template


# ==========================================
# PROMPT VERSIONING
# ==========================================

@app.post(
    "/templates/{template_id}/versions/",
    response_model=schemas.PromptVersionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_version(
    template_id: int,
    version_in: schemas.PromptVersionCreate,
    db: Session = Depends(get_db)
):
    template = db.query(models.PromptTemplate).filter(
        models.PromptTemplate.id == template_id
    ).first()

    if not template:
        raise HTTPException(
            status_code=404,
            detail="Template not found."
        )

    last_version = db.query(models.PromptVersion).filter(
        models.PromptVersion.template_id == template_id
    ).order_by(
        models.PromptVersion.version_number.desc()
    ).first()

    next_version = (
        last_version.version_number + 1
        if last_version else 1
    )

    variables = services.extract_variables(
        version_in.prompt_text
    )

    new_version = models.PromptVersion(
        template_id=template_id,
        version_number=next_version,
        prompt_text=version_in.prompt_text,
        variables=",".join(variables),
        author=version_in.author,
        commit_message=version_in.commit_message
    )

    try:
        db.add(new_version)
        db.commit()
        db.refresh(new_version)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Version conflict. Please retry."
        )

    return new_version


@app.get(
    "/templates/{template_id}/versions/",
    response_model=List[schemas.PromptVersionResponse]
)
def get_version_history(
    template_id: int,
    db: Session = Depends(get_db)
):
    template = db.query(models.PromptTemplate).filter(
        models.PromptTemplate.id == template_id
    ).first()

    if not template:
        raise HTTPException(
            status_code=404,
            detail="Template not found."
        )

    return db.query(models.PromptVersion).filter(
        models.PromptVersion.template_id == template_id
    ).order_by(
        models.PromptVersion.version_number.asc()
    ).all()


@app.patch(
    "/templates/{template_id}/versions/{version_number}"
)
def update_version(
    template_id: int,
    version_number: int,
    db: Session = Depends(get_db)
):
    version = db.query(models.PromptVersion).filter(
        models.PromptVersion.template_id == template_id,
        models.PromptVersion.version_number == version_number
    ).first()

    if not version:
        raise HTTPException(
            status_code=404,
            detail="Version not found."
        )

    if version.is_locked:
        raise HTTPException(
            status_code=409,
            detail="This version is locked and cannot be modified."
        )

    raise HTTPException(
        status_code=409,
        detail="Prompt versions are immutable. Create a new version instead."
    )


@app.get(
    "/templates/{template_id}/diff",
    response_model=schemas.DiffResponse
)
def get_version_diff(
    template_id: int,
    v1: int,
    v2: int,
    db: Session = Depends(get_db)
):
    versions = db.query(models.PromptVersion).filter(
        models.PromptVersion.template_id == template_id,
        models.PromptVersion.version_number.in_([v1, v2])
    ).all()

    version_map = {
        version.version_number: version
        for version in versions
    }

    if v1 not in version_map or v2 not in version_map:
        raise HTTPException(
            status_code=404,
            detail="One or both versions were not found."
        )

    diff_result = services.compute_text_diff(
        version_map[v1].prompt_text,
        version_map[v2].prompt_text
    )

    return {
        "template_id": template_id,
        "version_a": v1,
        "version_b": v2,
        "diff_text": diff_result
    }


# ==========================================
# ROOT
# ==========================================

@app.get("/")
def root():
    return {
        "message": "Prompt Versioning API is running."
    }


@app.post("/templates/{template_id}/versions/{version_number}/promote")
def promote_version(
    template_id: int,
    version_number: int,
    db: Session = Depends(get_db)
):
    version = db.query(models.PromptVersion).filter(
        models.PromptVersion.template_id == template_id,
        models.PromptVersion.version_number == version_number
    ).first()

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="Prompt version not found."
        )

    versions = db.query(models.PromptVersion).filter(
        models.PromptVersion.template_id == template_id
    ).all()

    for item in versions:
        item.is_production = (item.id == version.id)

    db.commit()

    return {
        "message": "Version promoted successfully.",
        "template_id": template_id,
        "version_number": version_number,
        "is_production": True
    }




# ==========================================
# LLM GENERATION
# ==========================================

@app.post(
    "/generate",
    response_model=schemas.GenerateResponse
)
def generate(request: schemas.GenerateRequest):
    try:
        start_time = time.perf_counter()

        generated_text = llm_service.generate_response(
            request.prompt
        )

        end_time = time.perf_counter()

        generation_time_ms = (end_time - start_time) * 1000

        return {
            "prompt": request.prompt,
            "response": generated_text,
            "model": llm_service.MODEL_NAME,
            "generation_time_ms": round(generation_time_ms, 2),
            "response_length": len(generated_text)
        }

    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"LLM service unavailable: {str(e)}"
        )


@app.post(
    "/generate/version",
    response_model=schemas.GenerateVersionResponse
)
def generate_from_version(
    request: schemas.GenerateVersionRequest,
    db: Session = Depends(get_db)
):
    version = db.query(models.PromptVersion).filter(
        models.PromptVersion.template_id == request.template_id,
        models.PromptVersion.version_number == request.version_number
    ).first()

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="Prompt version not found."
        )

    required_variables = services.extract_variables(
        version.prompt_text
    )

    if set(required_variables) != set(request.variables.keys()):
        raise HTTPException(
            status_code=422,
            detail={
                "required_variables": required_variables,
                "provided_variables": list(request.variables.keys())
            }
        )

    final_prompt = version.prompt_text

    for variable, value in request.variables.items():
        final_prompt = final_prompt.replace(
            "{" + variable + "}",
            value
        )

    try:
        start_time = time.perf_counter()

        generated_text = llm_service.generate_response(final_prompt)

        end_time = time.perf_counter()

        generation_time_ms = (end_time - start_time) * 1000

        return {
            "template_id": request.template_id,
            "version_number": request.version_number,
            "prompt": final_prompt,
            "response": generated_text,
            "model": llm_service.MODEL_NAME,
            "generation_time_ms": round(generation_time_ms, 2),
            "response_length": len(generated_text)
        }

    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"LLM service unavailable: {str(e)}"
        )


@app.post(
    "/generate/production",
    response_model=schemas.GenerateVersionResponse
)
def generate_from_production(
    request: schemas.GenerateVersionRequest,
    db: Session = Depends(get_db)
):
    version = db.query(models.PromptVersion).filter(
        models.PromptVersion.template_id == request.template_id,
        models.PromptVersion.is_production == True
    ).first()

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="No production version found for this template."
        )

    request.version_number = version.version_number

    return generate_from_version(request, db)

# ==========================================
# A/B EXPERIMENTS
# ==========================================

@app.post(
    "/experiments/",
    response_model=schemas.ExperimentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_experiment(
    request: schemas.ExperimentCreate,
    db: Session = Depends(get_db)
):
    experiment = models.Experiment(
        name=request.name,
        description=request.description,
        status="draft"
    )

    db.add(experiment)
    db.commit()
    db.refresh(experiment)

    return experiment


@app.post(
    "/experiments/{experiment_id}/variants/",
    response_model=schemas.ExperimentVariantResponse,
    status_code=status.HTTP_201_CREATED
)
def create_experiment_variant(
    experiment_id: int,
    request: schemas.ExperimentVariantCreate,
    db: Session = Depends(get_db)
):
    experiment = db.query(models.Experiment).filter(
        models.Experiment.id == experiment_id
    ).first()

    if experiment is None:
        raise HTTPException(
            status_code=404,
            detail="Experiment not found."
        )

    version = db.query(models.PromptVersion).filter(
        models.PromptVersion.id == request.prompt_version_id
    ).first()

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="Prompt version not found."
        )

    if request.variant_key not in ["A", "B"]:
        raise HTTPException(
            status_code=422,
            detail="Variant key must be A or B."
        )

    if not 0 < request.traffic_percentage <= 100:
        raise HTTPException(
            status_code=422,
            detail="Traffic percentage must be greater than 0 and at most 100."
        )

    existing_variant = db.query(models.ExperimentVariant).filter(
        models.ExperimentVariant.experiment_id == experiment_id,
        models.ExperimentVariant.variant_key == request.variant_key
    ).first()

    if existing_variant:
        raise HTTPException(
            status_code=409,
            detail="This variant already exists in the experiment."
        )

    existing_version = db.query(models.ExperimentVariant).filter(
        models.ExperimentVariant.experiment_id == experiment_id,
        models.ExperimentVariant.prompt_version_id == request.prompt_version_id
    ).first()

    if existing_version:
        raise HTTPException(
            status_code=409,
            detail="This prompt version is already used in the experiment."
        )

    variant = models.ExperimentVariant(
        experiment_id=experiment_id,
        prompt_version_id=request.prompt_version_id,
        variant_key=request.variant_key,
        traffic_percentage=request.traffic_percentage
    )

    db.add(variant)
    db.commit()
    db.refresh(variant)

    return variant


# ==========================================
# EXECUTE A/B EXPERIMENT
# ==========================================

@app.post(
    "/experiments/{experiment_id}/execute",
    response_model=schemas.ExperimentExecuteResponse
)
def execute_experiment_endpoint(
    experiment_id: int,
    request: schemas.ExperimentExecuteRequest,
    db: Session = Depends(get_db)
):
    try:
        result = experiment_service.execute_experiment(
            db=db,
            experiment_id=experiment_id,
            variables=request.variables
        )

        return result

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Experiment execution failed."
        )


# ==========================================
# GET EXPERIMENT RESULTS
# ==========================================

@app.get(
    "/experiments/{experiment_id}/results",
    response_model=List[schemas.ExperimentResultResponse]
)
def get_experiment_results(
    experiment_id: int,
    db: Session = Depends(get_db)
):
    experiment = db.query(models.Experiment).filter(
        models.Experiment.id == experiment_id
    ).first()

    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found.")

    return db.query(models.ExperimentResult).filter(
        models.ExperimentResult.experiment_id == experiment_id
    ).order_by(models.ExperimentResult.created_at.desc()).all()


# ==========================================
# GET EXPERIMENT METRICS
# ==========================================

@app.get(
    "/experiments/{experiment_id}/metrics",
    response_model=schemas.ExperimentMetricsResponse
)
def get_experiment_metrics(
    experiment_id: int,
    db: Session = Depends(get_db)
):
    experiment = db.query(models.Experiment).filter(
        models.Experiment.id == experiment_id
    ).first()

    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found.")

    variants = db.query(models.ExperimentVariant).filter(
        models.ExperimentVariant.experiment_id == experiment_id
    ).all()

    results = db.query(models.ExperimentResult).filter(
        models.ExperimentResult.experiment_id == experiment_id
    ).all()

    variant_metrics = []

    for variant in variants:
        variant_results = [
            r for r in results if r.variant_id == variant.id
        ]

        total = len(variant_results)

        format_values = [
            r.format_valid for r in variant_results
            if r.format_valid is not None
        ]

        json_values = [
            r.json_valid for r in variant_results
            if r.json_valid is not None
        ]

        variant_metrics.append(
            schemas.VariantMetricsResponse(
                variant_key=variant.variant_key,
                total_executions=total,
                average_generation_time_ms=(
                    sum(r.generation_time_ms for r in variant_results) / total
                    if total else 0
                ),
                average_response_length=(
                    sum(r.response_length for r in variant_results) / total
                    if total else 0
                ),
                format_validity_rate=(
                    sum(format_values) / len(format_values) * 100
                    if format_values else None
                ),
                json_validity_rate=(
                    sum(json_values) / len(json_values) * 100
                    if json_values else None
                )
            )
        )

    return schemas.ExperimentMetricsResponse(
        experiment_id=experiment_id,
        total_executions=len(results),
        variants=variant_metrics
    )

# BLIND HUMAN EVALUATION

@app.get(
    "/experiments/{experiment_id}/blind-evaluation",
    response_model=List[schemas.BlindEvaluationItem]
)
def get_blind_evaluation(
    experiment_id: int,
    db: Session = Depends(get_db)
):
    experiment = db.query(models.Experiment).filter(
        models.Experiment.id == experiment_id
    ).first()

    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found.")

    results = db.query(models.ExperimentResult).filter(
        models.ExperimentResult.experiment_id == experiment_id
    ).all()

    return [
        schemas.BlindEvaluationItem(
            result_id=r.id,
            input_text=r.input_text,
            generated_response=r.generated_response
        )
        for r in results
    ]


@app.post(
    "/evaluations/{result_id}",
    response_model=schemas.HumanEvaluationResponse
)
def submit_human_evaluation(
    result_id: int,
    request: schemas.HumanEvaluationCreate,
    db: Session = Depends(get_db)
):
    result = db.query(models.ExperimentResult).filter(
        models.ExperimentResult.id == result_id
    ).first()

    if result is None:
        raise HTTPException(status_code=404, detail="Result not found.")

    if not 1 <= request.score <= 5:
        raise HTTPException(
            status_code=422,
            detail="Score must be between 1 and 5."
        )

    evaluation = models.HumanEvaluation(
        result_id=result_id,
        evaluator_id=request.evaluator_id,
        score=request.score,
        feedback=request.feedback
    )

    db.add(evaluation)

    try:
        db.commit()
        db.refresh(evaluation)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This evaluator has already evaluated this result."
        )

    return evaluation



@app.get("/experiments/{experiment_id}/statistics")
def get_experiment_statistics(
    experiment_id: int,
    db: Session = Depends(get_db)
):
    experiment = db.query(models.Experiment).filter(
        models.Experiment.id == experiment_id
    ).first()

    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found.")

    result = statistical_service.analyze_experiment(db, experiment_id)

    if result is None:
        raise HTTPException(
            status_code=400,
            detail="Statistical analysis requires exactly two variants: A and B."
        )

    minimum_executions = 30
    result["minimum_executions_required"] = minimum_executions
    result["winner_confirmation_allowed"] = (
        result["total_executions"] >= minimum_executions
    )

    if not result["winner_confirmation_allowed"]:
        result["decision_status"] = "Insufficient data"
        result["decision_message"] = (
            f"At least {minimum_executions} executions are required "
            "before confirming a winner."
        )
    else:
        result["decision_status"] = "Eligible for statistical decision"
        result["decision_message"] = (
            "Minimum execution requirement satisfied. "
            "Review statistical significance before confirming a winner."
        )

    return result


