"""Pydantic schemas for API request/response models."""

from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field
from typing import Any, Optional


class ResearchDepth(str, Enum):
    """Research depth levels."""

    QUICK = "quick"
    STANDARD = "standard"
    DEEP = "deep"


class ResearchStatus(str, Enum):
    """Research task status."""

    PENDING = "pending"
    PLANNING = "planning"
    SEARCHING = "searching"
    SYNTHESIZING = "synthesizing"
    EVALUATING = "evaluating"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# ─── Request Models ───


class ResearchType(str, Enum):
    """Research type presets."""

    GENERAL = "general"          # 通用研究
    PAPER = "paper"              # 论文研究
    TECH_STACK = "tech_stack"    # 技术选型
    MARKET = "market"            # 市场分析


class ResearchRequest(BaseModel):
    """Create a new research task."""

    query: str = Field(..., min_length=1, max_length=2000, description="Research query")
    model: Optional[str] = Field(None, description="LLM model name (uses default if omitted)")
    max_agents: Optional[int] = Field(None, ge=1, le=5, description="Max parallel sub-agents")
    # depth: ResearchDepth = Field(ResearchDepth.STANDARD, description="Research depth level")
    research_type: ResearchType = Field(ResearchType.GENERAL, description="Research type preset")
    template_id: Optional[str] = Field(None, description="Research template ID")


class ExportRequest(BaseModel):
    """Export research report."""

    format: str = Field("markdown", pattern="^(markdown|html|pdf)$")


# ─── Response Models ───


class SourceItem(BaseModel):
    """A cited source in the research report."""

    title: str
    url: str
    citation: int


class CostInfo(BaseModel):
    """Token cost information."""

    total_tokens: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    estimated_cost: float = 0.0


class ResearchResponse(BaseModel):
    """Full research result."""

    id: str
    query: str
    status: ResearchStatus
    report: Optional[str] = None
    sources: list[SourceItem] = []
    quality_score: Optional[int] = None
    cost: CostInfo = CostInfo()
    model: str = ""
    depth: ResearchDepth = ResearchDepth.STANDARD
    template_id: Optional[str] = None
    selected_agents: list[str] = []
    created_at: datetime
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None


class ResearchListItem(BaseModel):
    """Research list summary (without full report)."""

    id: str
    query: str
    status: ResearchStatus
    quality_score: Optional[int] = None
    model: str
    created_at: datetime
    duration_seconds: Optional[float] = None


# ─── SSE Event Models ───


class SSEProgressEvent(BaseModel):
    """SSE progress event data."""

    stage: str
    message: str
    agent: Optional[str] = None
    agent_name: Optional[str] = None
    progress: Optional[int] = None  # 0-100


class SSEDoneEvent(BaseModel):
    """SSE completion event data."""

    id: str
    status: ResearchStatus
    quality_score: Optional[int] = None


class SSEErrorEvent(BaseModel):
    """SSE error event data."""

    error: str
    detail: Optional[str] = None


# ─── Models API ───


class ModelInfo(BaseModel):
    """Available model information."""

    id: str
    name: str
    provider: str
    is_default: bool = False


class ModelListResponse(BaseModel):
    """List of available models."""

    models: list[ModelInfo]
    current: str


# ─── Agent / Template API ───


class AgentConfigRequest(BaseModel):
    """Create or update an agent definition."""

    id: str = Field(..., min_length=1, max_length=32)
    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=1)
    system_prompt: str = Field(..., min_length=1)
    tools: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list, description="Keywords for dynamic routing")
    is_active: bool = True


class AgentConfigResponse(AgentConfigRequest):
    """Agent definition returned to the frontend."""

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ResearchTemplateRequest(BaseModel):
    """Create or update a research template."""

    id: str = Field(..., min_length=1, max_length=32)
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    agents: list[str] = Field(default_factory=list)
    system_prompt: Optional[str] = None
    workflow: dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True


class ResearchTemplateResponse(ResearchTemplateRequest):
    """Research template with resolved team metadata."""

    agent_details: list[AgentConfigResponse] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class RouteAgentsRequest(BaseModel):
    """Preview which agents a template would use for a query."""

    query: str = Field(..., min_length=1, max_length=2000)


class RouteAgentsResponse(BaseModel):
    """Dynamic routing preview."""

    template_id: str
    selected_agents: list[str]
    agent_details: list[AgentConfigResponse]
    tools: list[str]
