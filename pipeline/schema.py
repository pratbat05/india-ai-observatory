"""Typed records. Anything that breaks these rules stops the export."""
from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .classify import DOMAINS, INVOLVEMENT, LENS, STAGES
from .config import CODES
from .evidence import STATUSES

Dom, Lens, Stage = Literal[tuple(DOMAINS.values())], Literal[tuple(LENS.values())], Literal[tuple(STAGES)]
Tier, Status = Literal["E1", "E2", "E3", "E4"], Literal[tuple(STATUSES)]
Jurisdiction = Literal[tuple(CODES)]


class Row(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Article(Row):
    article_id: str
    event_id: Optional[str]
    headline: str = Field(min_length=5)
    publisher: str
    source_url: str = Field(pattern="^https?://")
    canonical_url: str
    publication_date: Optional[date]
    event_date: Optional[date]
    retrieval_date: date
    source_type: str
    source_tier: Tier
    state_scope: Jurisdiction
    raw_text_excerpt: Optional[str]
    content_hash: str
    language: str
    retrieval_method: str
    verification_status: Status


class Event(Row):
    event_id: str
    event_title: str
    event_summary: str = Field(min_length=20)
    what_happened: str
    why_it_happened: Optional[str]
    who_is_involved: list[str] = Field(min_length=1)
    stakeholder_roles: list[str]
    where_it_happened: str
    event_date: Optional[date]
    first_reported_date: date
    latest_update_date: date
    geographic_scope: Literal["State", "National"]
    state: Jurisdiction
    district: Optional[str]
    primary_domain: Dom
    secondary_domains: list[Dom]
    safl_lens: list[Lens]
    activity_types: list[str] = Field(min_length=1)
    sector: str
    implementation_stage: Stage
    government_involvement: Literal[tuple(INVOLVEMENT)]
    funding_amount: Optional[int]
    funding_currency: Optional[Literal["INR", "USD"]]
    funding_status: Optional[str]
    significance_score: int = Field(ge=0, le=100)
    significance_category: Literal["High", "Medium", "Low"]
    significance_rationale: str
    score_scale: int = Field(ge=0, le=5)
    score_commitment: int = Field(ge=0, le=5)
    score_capacity: int = Field(ge=0, le=5)
    score_strategic: int = Field(ge=0, le=5)
    score_progress: int = Field(ge=0, le=5)
    scope_relevance: Literal["Direct", "Contextual"]
    evidence_confidence: Tier
    verification_status: Status
    primary_source_url: Optional[str]
    supporting_source_urls: list[str]
    supporting_evidence_excerpt: str = Field(min_length=5)
    article_count: int = Field(ge=1)
    initiative: Optional[str]
    human_review_required: bool
    last_updated: date

    @model_validator(mode="after")
    def consistent(self):
        assert self.first_reported_date <= self.latest_update_date
        assert (self.funding_amount is None) == (self.funding_currency is None)
        assert self.evidence_confidence not in ("E1", "E2") or self.primary_source_url
        assert self.verification_status != "Verified" or self.primary_source_url
        return self


class Stakeholder(Row):
    event_id: str
    stakeholder_id: str
    stakeholder_name: str
    stakeholder_type: str
    stakeholder_role: str
    state_or_national_scope: Jurisdiction
    official_url: Optional[str]


def to_csv(model):
    """Lists become '; ' separated text, missing values become empty cells."""
    return {k: "; ".join(v) if isinstance(v, list) else "" if v is None else v for k, v in model.model_dump().items()}
