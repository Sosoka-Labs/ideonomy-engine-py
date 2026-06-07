"""Pydantic models for the Ideonomy Engine."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class Division(BaseModel):
    """One of Gunkel's 235 thematic divisions of ideas."""

    id: int
    theme: str
    binomen: str
    group_id: int = Field(alias="groupId")
    keywords: list[str]
    core_question: str = Field(alias="coreQuestion")
    guiding_questions: list[str] = Field(alias="guidingQuestions")

    model_config = {"populate_by_name": True}


class OrganonList(BaseModel):
    """A list of conceptual items used for combinatorial reasoning."""

    id: str
    name: str
    description: str
    items: list[str]


class ReasoningProfile(BaseModel):
    """A curated set of divisions optimized for a reasoning style."""

    id: str
    name: str
    description: str
    division_themes: list[str] = Field(alias="divisionThemes")
    keywords: list[str]

    model_config = {"populate_by_name": True}


class LensResult(BaseModel):
    """A single lens analysis applied to a problem."""

    division: Division
    core_question: str = Field(alias="coreQuestion")
    guiding_questions: list[str] = Field(alias="guidingQuestions")
    relevant_organon_items: list[dict[str, Any]] = Field(alias="relevantOrganonItems")
    cross_domain_prompts: list[str] = Field(alias="crossDomainPrompts")

    model_config = {"populate_by_name": True}


class ReasoningMeta(BaseModel):
    """Metadata for a reasoning result."""

    division_count: int = Field(alias="divisionCount")
    profile_used: str = Field(alias="profileUsed")
    timestamp: str

    model_config = {"populate_by_name": True}


class ReasoningResult(BaseModel):
    """The full output of an ideonomic reasoning session."""

    problem: str
    profile: ReasoningProfile
    lenses: list[LensResult]
    meta: ReasoningMeta


class ReasoningOptions(BaseModel):
    """Options for the reasoning engine."""

    profile: str | None = None
    divisions: list[str] | None = None
    lens_count: int | None = Field(default=None, alias="lensCount")
    format: str | None = None

    model_config = {"populate_by_name": True}


class DrillResult(LensResult):
    """Extended lens result with sub-questions for deeper exploration."""

    sub_questions: list[str] = Field(alias="subQuestions")

    model_config = {"populate_by_name": True}


class ChainResult(BaseModel):
    """Result of chaining two lenses together."""

    source_lens: str = Field(alias="sourceLens")
    target_lens: str = Field(alias="targetLens")
    bridge_insights: list[str] = Field(alias="bridgeInsights")
    chain_prompts: list[str] = Field(alias="chainPrompts")
    result: LensResult

    model_config = {"populate_by_name": True}


class Tension(BaseModel):
    """A tension between two lenses."""

    lens1: str
    lens2: str
    description: str


class Convergence(BaseModel):
    """A convergence across multiple lenses."""

    lenses: list[str]
    description: str


class Surprise(BaseModel):
    """A surprising cross-domain connection."""

    lens: str
    description: str


class SynthesisResult(BaseModel):
    """The full synthesis result."""

    tensions: list[Tension]
    convergences: list[Convergence]
    surprises: list[Surprise]
    summary: str


class SessionEntry(BaseModel):
    """A single entry in a session's history."""

    type: str
    timestamp: str
    result: ReasoningResult
    meta: dict[str, Any] | None = None


class SessionEntryInput(BaseModel):
    """Input for adding an entry (timestamp auto-generated)."""

    type: str
    result: ReasoningResult
    meta: dict[str, Any] | None = None


class Session(BaseModel):
    """A persistent reasoning session."""

    id: str
    problem: str
    created_at: str = Field(alias="createdAt")
    updated_at: str = Field(alias="updatedAt")
    history: list[SessionEntry]

    model_config = {"populate_by_name": True}
