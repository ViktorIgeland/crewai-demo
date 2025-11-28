"""Pydantic models for structured output between crews."""
from pydantic import BaseModel, Field


# ============================================================================
# Feedback Analysis Crew Output Models
# ============================================================================

class SentimentResult(BaseModel):
    """Sentiment analysis result for a single feedback entry."""
    feedback_id: int = Field(description="The feedback entry number")
    sentiment: str = Field(description="Overall sentiment: positive, negative, neutral, or mixed")
    satisfaction_score: int = Field(ge=1, le=10, description="Satisfaction score from 1-10")
    emotions: list[str] = Field(description="Key emotions detected (e.g., frustration, excitement)")
    pain_points: list[str] = Field(default_factory=list, description="Pain points mentioned")
    positive_aspects: list[str] = Field(default_factory=list, description="Positive aspects mentioned")


class SentimentAnalysisOutput(BaseModel):
    """Complete output from sentiment analysis task."""
    individual_results: list[SentimentResult] = Field(description="Analysis for each feedback entry")
    common_pain_points: list[str] = Field(description="Pain points mentioned across multiple feedback entries")
    common_positives: list[str] = Field(description="Positive aspects mentioned across multiple entries")
    overall_satisfaction: float = Field(description="Average satisfaction score across all feedback")
    summary: str = Field(description="Executive summary of the sentiment analysis")


class ExtractedFeature(BaseModel):
    """A single extracted feature request."""
    name: str = Field(description="Clear, concise feature name")
    description: str = Field(description="What the customer is asking for")
    user_need: str = Field(description="The underlying user need or problem")
    mention_count: int = Field(ge=1, description="Number of customers who mentioned similar requests")
    impact: str = Field(description="Potential impact: high, medium, or low")
    related_pain_points: list[str] = Field(default_factory=list, description="Related pain points from sentiment analysis")


class FeatureExtractionOutput(BaseModel):
    """Complete output from feature extraction task."""
    features: list[ExtractedFeature] = Field(description="List of extracted features")
    total_features_found: int = Field(description="Total count of unique features extracted")
    summary: str = Field(description="Brief summary of extracted features")


# ============================================================================
# Prioritization Crew Output Models
# ============================================================================

class TechnicalEstimate(BaseModel):
    """Technical effort estimate for a feature."""
    feature_name: str = Field(description="Name of the feature being estimated")
    tshirt_size: str = Field(description="T-shirt size: XS, S, M, L, or XL")
    time_range: str = Field(description="Estimated development time (e.g., '1-2 weeks')")
    complexity_factors: list[str] = Field(description="Factors contributing to complexity")
    dependencies: list[str] = Field(default_factory=list, description="Dependencies on other systems/features")
    risks: list[str] = Field(default_factory=list, description="Technical risks or blockers")
    required_skills: list[str] = Field(description="Required expertise/skills")


class EffortEstimationOutput(BaseModel):
    """Complete output from effort estimation task."""
    estimates: list[TechnicalEstimate] = Field(description="Technical estimates for each feature")
    summary: str = Field(description="Summary of estimation findings")


class RICEScore(BaseModel):
    """RICE scoring breakdown for a feature."""
    reach: int = Field(description="How many customers will this impact")
    impact: float = Field(description="Impact score: 3=massive, 2=high, 1=medium, 0.5=low, 0.25=minimal")
    confidence: float = Field(description="Confidence percentage: 1.0, 0.8, or 0.5")
    effort: int = Field(ge=1, description="Effort in person-weeks")
    score: float = Field(description="Calculated RICE score")


class PrioritizedFeature(BaseModel):
    """A feature with full prioritization details."""
    name: str = Field(description="Feature name")
    description: str = Field(description="Brief feature description")
    rice_score: RICEScore = Field(description="RICE scoring breakdown")
    priority_tier: str = Field(description="Priority tier: P0, P1, P2, or P3")
    recommended_quarter: str = Field(description="Recommended implementation quarter")
    justification: str = Field(description="Brief justification for the priority")
    is_quick_win: bool = Field(default=False, description="Whether this is a quick win (high impact, low effort)")


class PrioritizationOutput(BaseModel):
    """Complete output from prioritization task."""
    prioritized_features: list[PrioritizedFeature] = Field(description="Features ranked by RICE score")
    executive_summary: str = Field(description="Summary of top 3 priorities")
    quick_wins: list[str] = Field(description="List of quick win feature names")
    total_features_prioritized: int = Field(description="Total count of prioritized features")


# ============================================================================
# Output Crew Output Models
# ============================================================================

class TrelloCardToCreate(BaseModel):
    """A Trello card to be created (agent output before creation)."""
    title: str = Field(description="Clear, actionable card title")
    description: str = Field(description="Detailed card description with Markdown formatting")
    list_name: str = Field(
        default="To Do",
        description="Target list: 'High Priority', 'To Do', or 'Backlog'"
    )
    labels: list[str] = Field(
        default_factory=list,
        description="Label colors to apply: red, orange, yellow, green, blue, purple"
    )
    priority: str = Field(default="P2", description="Priority tier: P0, P1, P2, or P3")


class TrelloCardsToCreateOutput(BaseModel):
    """Complete output from agent with cards to be created."""
    cards: list[TrelloCardToCreate] = Field(description="List of cards to create")
    summary: str = Field(description="Brief summary of what cards are being created")


class TrelloCardCreated(BaseModel):
    """Information about a created Trello card (after creation)."""
    title: str = Field(description="Card title")
    list_name: str = Field(description="List the card was added to")
    labels: list[str] = Field(default_factory=list, description="Labels applied")
    url: str = Field(default="", description="URL to the card if available")
    success: bool = Field(description="Whether the card was created successfully")
    error_message: str = Field(default="", description="Error message if creation failed")


class TrelloCardsOutput(BaseModel):
    """Complete output from Trello card creation task."""
    cards_created: list[TrelloCardCreated] = Field(description="List of created cards")
    total_created: int = Field(description="Total count of successfully created cards")
    total_failed: int = Field(default=0, description="Count of failed card creations")
    summary: str = Field(description="Summary of card creation results")


class SlackNotificationOutput(BaseModel):
    """Output from Slack notification task."""
    message_sent: bool = Field(description="Whether the message was sent successfully")
    message_preview: str = Field(description="Preview of the message content")
    error_message: str = Field(default="", description="Error message if sending failed")


# ============================================================================
# Critical Issue Escalation Models (for conditional flow demo)
# ============================================================================

class CriticalIssueAlert(BaseModel):
    """Alert for a critical issue that requires immediate attention."""
    issue_title: str = Field(description="Brief title of the critical issue")
    severity: str = Field(description="Severity level: critical, urgent, or high")
    affected_customers: int = Field(description="Estimated number of affected customers")
    description: str = Field(description="Description of the issue and its impact")
    recommended_action: str = Field(description="Recommended immediate action")
    source_feedback_ids: list[int] = Field(description="IDs of feedback entries reporting this issue")


class CriticalEscalationOutput(BaseModel):
    """Output from critical issue escalation."""
    alerts: list[CriticalIssueAlert] = Field(description="List of critical issues found")
    escalation_sent: bool = Field(description="Whether escalation was sent")
    escalation_channel: str = Field(default="slack", description="Channel used for escalation")
    summary: str = Field(description="Summary of the escalation")
