from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    Float,
    CheckConstraint
)

from sqlalchemy.orm import relationship

from .database import Base


# ==========================================
# PROMPT TEMPLATE
# ==========================================

class PromptTemplate(Base):

    __tablename__ = "prompt_templates"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(
        String(100),
        unique=True,
        index=True,
        nullable=False
    )

    description = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    versions = relationship(
        "PromptVersion",
        back_populates="template",
        cascade="all, delete-orphan"
    )


# ==========================================
# PROMPT VERSION
# ==========================================

class PromptVersion(Base):

    __tablename__ = "prompt_versions"

    id = Column(Integer, primary_key=True, index=True)

    template_id = Column(
        Integer,
        ForeignKey("prompt_templates.id"),
        nullable=False
    )

    version_number = Column(Integer, nullable=False)

    prompt_text = Column(Text, nullable=False)

    variables = Column(Text, nullable=True)

    author = Column(String(100), nullable=False)

    commit_message = Column(Text, nullable=False)

    is_locked = Column(Boolean, default=False, nullable=False)

    is_production = Column(Boolean, default=False, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    template = relationship(
        "PromptTemplate",
        back_populates="versions"
    )

    __table_args__ = (
        UniqueConstraint(
            "template_id",
            "version_number",
            name="uq_template_version"
        ),
    )


# ==========================================
# EXPERIMENT
# ==========================================

class Experiment(Base):

    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    description = Column(Text, nullable=True)

    status = Column(
        String(20),
        default="draft",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    variants = relationship(
        "ExperimentVariant",
        back_populates="experiment"
    )

    results = relationship(
        "ExperimentResult",
        back_populates="experiment"
    )


# ==========================================
# EXPERIMENT VARIANT
# ==========================================

class ExperimentVariant(Base):

    __tablename__ = "experiment_variants"

    id = Column(Integer, primary_key=True, index=True)

    experiment_id = Column(
        Integer,
        ForeignKey("experiments.id"),
        nullable=False
    )

    prompt_version_id = Column(
        Integer,
        ForeignKey("prompt_versions.id"),
        nullable=False
    )

    variant_key = Column(
        String(1),
        nullable=False
    )

    traffic_percentage = Column(
        Float,
        nullable=False
    )

    experiment = relationship(
        "Experiment",
        back_populates="variants"
    )

    prompt_version = relationship(
        "PromptVersion"
    )

    results = relationship(
        "ExperimentResult",
        back_populates="variant"
    )

    __table_args__ = (
        UniqueConstraint(
            "experiment_id",
            "variant_key",
            name="uq_experiment_variant_key"
        ),
        UniqueConstraint(
            "experiment_id",
            "prompt_version_id",
            name="uq_experiment_prompt_version"
        ),
        CheckConstraint(
            "traffic_percentage > 0 AND traffic_percentage <= 100",
            name="check_traffic_percentage"
        ),
        CheckConstraint(
            "variant_key IN ('A', 'B')",
            name="check_variant_key"
        )
    )


# ==========================================
# EXPERIMENT RESULT / EXECUTION LOG
# ==========================================

class ExperimentResult(Base):

    __tablename__ = "experiment_results"

    id = Column(Integer, primary_key=True, index=True)

    experiment_id = Column(
        Integer,
        ForeignKey("experiments.id"),
        nullable=False
    )

    variant_id = Column(
        Integer,
        ForeignKey("experiment_variants.id"),
        nullable=False
    )

    input_text = Column(Text, nullable=False)

    generated_response = Column(Text, nullable=False)

    model = Column(String(100), nullable=False)

    generation_time_ms = Column(Float, nullable=False)

    response_length = Column(Integer, nullable=False)

    format_valid = Column(Boolean, nullable=True)
    json_valid = Column(Boolean, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    experiment = relationship(
        "Experiment",
        back_populates="results"
    )

    variant = relationship(
        "ExperimentVariant",
        back_populates="results"
    )

# ==========================================
# BLIND HUMAN EVALUATION
# ==========================================

class HumanEvaluation(Base):

    __tablename__ = "human_evaluations"

    id = Column(Integer, primary_key=True, index=True)

    result_id = Column(
        Integer,
        ForeignKey("experiment_results.id"),
        nullable=False
    )

    evaluator_id = Column(String(100), nullable=False)

    score = Column(Integer, nullable=False)

    feedback = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        CheckConstraint(
            "score >= 1 AND score <= 5",
            name="check_human_evaluation_score"
        ),
        UniqueConstraint(
            "result_id",
            "evaluator_id",
            name="uq_result_evaluator"
        )
    )