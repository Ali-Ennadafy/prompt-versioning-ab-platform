from pydantic import BaseModel, ConfigDict, field_validator
from typing import List, Optional
from datetime import datetime

from . import services


# ==========================================
# Prompt Version Schemas
# ==========================================

# Create a new prompt version
class PromptVersionCreate(BaseModel):

    prompt_text: str
    author: str
    commit_message: str

    @field_validator("prompt_text")
    @classmethod
    def validate_prompt(cls, value):

        if not services.validate_variables(value):
            raise ValueError(
                "Invalid dynamic variable syntax."
            )

        return value


# Prompt version response
class PromptVersionResponse(BaseModel):

    id: int
    template_id: int
    version_number: int
    prompt_text: str
    variables: List[str] = []
    author: str
    commit_message: str
    is_locked: bool
    is_production: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator("variables", mode="before")
    @classmethod
    def parse_variables(cls, value):

        if isinstance(value, str):
            return [
                item for item in value.split(",") if item
            ]

        return value or []


# ==========================================
# Prompt Template Schemas
# ==========================================

# Create prompt template
class PromptTemplateCreate(BaseModel):

    name: str
    description: Optional[str] = None
    initial_prompt_text: str
    author: str
    commit_message: str

    @field_validator("initial_prompt_text")
    @classmethod
    def validate_prompt(cls, value):

        if not services.validate_variables(value):
            raise ValueError(
                "Invalid dynamic variable syntax."
            )

        return value


# Prompt template response
class PromptTemplateResponse(BaseModel):

    id: int
    name: str
    description: Optional[str]
    created_at: datetime
    versions: List[PromptVersionResponse] = []

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# Diff Schema
# ==========================================

class DiffResponse(BaseModel):

    template_id: int
    version_a: int
    version_b: int
    diff_text: str


# ==========================================
# LLM Generation Schemas
# ==========================================

# LLM generation request
class GenerateRequest(BaseModel):

    prompt: str


# LLM generation response
class GenerateResponse(BaseModel):

    prompt: str
    response: str
    model: str
    generation_time_ms: float
    response_length: int


# Generate response using a stored prompt version
class GenerateVersionRequest(BaseModel):
    template_id: int
    version_number: int
    variables: dict[str, str]


class GenerateVersionResponse(BaseModel):
    template_id: int
    version_number: int
    prompt: str
    response: str
    model: str
    generation_time_ms: float
    response_length: int
    

# Create an experiment
class ExperimentCreate(BaseModel):
    name: str
    description: Optional[str] = None


# Create an experiment variant
class ExperimentVariantCreate(BaseModel):
    prompt_version_id: int
    variant_key: str
    traffic_percentage: float


# Experiment variant response
class ExperimentVariantResponse(BaseModel):
    id: int
    experiment_id: int
    prompt_version_id: int
    variant_key: str
    traffic_percentage: float

    model_config = ConfigDict(from_attributes=True)


# Experiment response
class ExperimentResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    status: str
    created_at: datetime
    variants: List[ExperimentVariantResponse] = []

    model_config = ConfigDict(from_attributes=True)
    
# EXPERIMENT EXECUTION SCHEMAS

class ExperimentExecuteRequest(BaseModel):
    variables: dict[str, str]


class ExperimentExecuteResponse(BaseModel):
    experiment_id: int
    variant: str
    prompt_version_id: int
    response: str
    model: str
    generation_time_ms: float
    response_length: int
    result_id: int
    format_valid: Optional[bool] = None
    json_valid: Optional[bool] = None


# EXPERIMENT RESULTS & METRICS SCHEMAS

class ExperimentResultResponse(BaseModel):
    id: int
    experiment_id: int
    variant_id: int
    input_text: str
    generated_response: str
    model: str
    generation_time_ms: float
    response_length: int
    format_valid: Optional[bool] = None
    json_valid: Optional[bool] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VariantMetricsResponse(BaseModel):
    variant_key: str
    total_executions: int
    average_generation_time_ms: float
    average_response_length: float
    format_validity_rate: Optional[float] = None
    json_validity_rate: Optional[float] = None


class ExperimentMetricsResponse(BaseModel):
    experiment_id: int
    total_executions: int
    variants: List[VariantMetricsResponse]


# BLIND HUMAN EVALUATION SCHEMAS

class BlindEvaluationItem(BaseModel):
    result_id: int
    input_text: str
    generated_response: str


class HumanEvaluationCreate(BaseModel):
    evaluator_id: str
    score: int
    feedback: Optional[str] = None


class HumanEvaluationResponse(BaseModel):
    id: int
    result_id: int
    evaluator_id: str
    score: int
    feedback: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)