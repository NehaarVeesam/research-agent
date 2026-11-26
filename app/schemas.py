"""Pydantic models for research reports and their citations."""

from pydantic import BaseModel, ConfigDict, Field


class EvidenceReference(BaseModel):
    """An exact quote and the identifier of its source."""

    model_config = ConfigDict(extra="forbid")
    source_id: str = Field(min_length=1)
    quote: str = Field(min_length=1)


class Finding(BaseModel):
    """A research claim with at least one evidence reference."""

    model_config = ConfigDict(extra="forbid")
    claim: str = Field(min_length=1)
    evidence: list[EvidenceReference] = Field(min_length=1)


class ResearchReport(BaseModel):
    """The research findings and gaps in the available evidence."""

    model_config = ConfigDict(extra="forbid")
    findings: list[Finding]
    evidence_gaps: list[str]
