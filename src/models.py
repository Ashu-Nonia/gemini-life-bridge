"""Pydantic data models for structured Gemini analysis and safety verification."""

from typing import Any, Literal
from pydantic import BaseModel, Field

UrgencyLevel = Literal["Low", "Medium", "High/Crisis"]
RiskCategory = Literal[
    "none",
    "mental_health",
    "self_harm",
    "substance_abuse",
    "medical_emergency",
]


class ActionChecklistItem(BaseModel):
    """A single step in the structured action checklist."""

    step_number: int = Field(..., ge=1, description="Sequential step number starting at 1.")
    action: str = Field(..., min_length=1, description="Clear, actionable checklist item.")
    details: str = Field(..., min_length=1, description="Practical guidance on how to do this step.")
    estimated_cost: str = Field(
        default="Free",
        description="Expected cost for this step (should be 'Free' for non-crisis plans).",
    )
    beginner_friendly: bool = Field(
        default=True,
        description="Whether a stressed beginner can execute this without specialized knowledge.",
    )


class AnalysisResult(BaseModel):
    """Structured output extracted by Gemini 3.5 Flash Lite from messy multimodal input."""

    detected_situation: str = Field(
        ...,
        description="Concise summary of the user's situation extracted from text, audio, video, or notes.",
    )
    urgency_level: UrgencyLevel = Field(
        ...,
        description="Assessed urgency: Low, Medium, or High/Crisis.",
    )
    key_problems: list[str] = Field(
        default_factory=list,
        description="Bullet list of the core problems identified.",
    )
    draft_action_plan: list[ActionChecklistItem] = Field(
        default_factory=list,
        description="Step-by-step draft checklist prior to verification.",
    )
    risk_categories: list[RiskCategory] = Field(
        default_factory=list,
        description="Detected safety risk categories: none, mental_health, self_harm, substance_abuse, medical_emergency.",
    )

    def to_core_json(self) -> dict[str, Any]:
        """Return the core 4-field JSON structure requested by the application spec."""
        return {
            "detected_situation": self.detected_situation,
            "urgency_level": self.urgency_level,
            "key_problems": self.key_problems,
            "draft_action_plan": [item.model_dump() for item in self.draft_action_plan],
        }


class HelplineEntry(BaseModel):
    """A verified helpline entry in the trusted Indian helpline directory."""

    id: str
    name: str
    number: str
    alt_number: str | None = None
    coverage: str
    availability: str
    cost: str
    description: str
    categories: list[str]


class VerificationCheck(BaseModel):
    """Result of an individual safety or feasibility verification check."""

    check_name: str
    passed: bool
    notes: str


class VerificationReport(BaseModel):
    """Explicit verification output produced before displaying any actions."""

    is_crisis: bool
    verified: bool
    badge_label: str
    matched_risk_categories: list[str]
    recommended_helplines: list[HelplineEntry]
    all_trusted_helplines: list[HelplineEntry]
    family_conversation_guide: dict[str, Any] | None = None
    checks: list[VerificationCheck]
    adjusted_action_plan: list[ActionChecklistItem]
    verification_summary: str
