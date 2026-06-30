"""Agent and research template configuration routes."""

from fastapi import APIRouter, HTTPException

from agent.registry import select_agent_ids
from api.schemas import (
    AgentConfigRequest,
    AgentConfigResponse,
    ResearchTemplateRequest,
    ResearchTemplateResponse,
    RouteAgentsRequest,
    RouteAgentsResponse,
)
from db.models import AgentConfig, Database, ResearchTemplate

router = APIRouter(tags=["templates"])


def _agent_to_response(agent: AgentConfig) -> AgentConfigResponse:
    return AgentConfigResponse(
        id=agent.id,
        name=agent.name,
        description=agent.description,
        system_prompt=agent.system_prompt,
        tools=agent.tools or [],
        keywords=agent.keywords or [],
        is_active=agent.is_active,
        created_at=agent.created_at,
        updated_at=agent.updated_at,
    )


def _template_to_response(
    template: ResearchTemplate,
    agent_details: list[AgentConfigResponse],
) -> ResearchTemplateResponse:
    tools = sorted({tool for agent in agent_details for tool in agent.tools})
    return ResearchTemplateResponse(
        id=template.id,
        name=template.name,
        description=template.description,
        agents=template.agents or [],
        system_prompt=template.system_prompt,
        workflow=template.workflow or {},
        is_active=template.is_active,
        agent_details=agent_details,
        tools=tools,
        created_at=template.created_at,
        updated_at=template.updated_at,
    )


async def _resolve_agent_details(db: Database, agent_ids: list[str]) -> list[AgentConfigResponse]:
    details = []
    for agent_id in agent_ids:
        agent = await db.get_agent(agent_id)
        if agent and agent.is_active:
            details.append(_agent_to_response(agent))
    return details


@router.get("/api/agents", response_model=list[AgentConfigResponse])
async def list_agents(active_only: bool = True):
    """List configured agents."""
    db = Database()
    agents = await db.list_agents(active_only=active_only)
    return [_agent_to_response(agent) for agent in agents]


@router.post("/api/agents", response_model=AgentConfigResponse, status_code=201)
async def create_agent(request: AgentConfigRequest):
    """Create a new agent definition."""
    db = Database()
    existing = await db.get_agent(request.id)
    if existing:
        raise HTTPException(status_code=409, detail="Agent already exists")

    record = AgentConfig(**request.model_dump())
    await db.save_agent(record)
    saved = await db.get_agent(request.id)
    return _agent_to_response(saved)


@router.put("/api/agents/{agent_id}", response_model=AgentConfigResponse)
async def update_agent(agent_id: str, request: AgentConfigRequest):
    """Update an agent definition."""
    if agent_id != request.id:
        raise HTTPException(status_code=400, detail="Agent ID mismatch")

    db = Database()
    existing = await db.get_agent(agent_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Agent not found")

    await db.update_agent(agent_id, request.model_dump())
    updated = await db.get_agent(agent_id)
    return _agent_to_response(updated)


@router.delete("/api/agents/{agent_id}", status_code=204)
async def delete_agent(agent_id: str):
    """Delete an agent definition."""
    db = Database()
    deleted = await db.delete_agent(agent_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Agent not found")


@router.get("/api/templates", response_model=list[ResearchTemplateResponse])
async def list_templates(active_only: bool = True):
    """List research templates with resolved team metadata."""
    db = Database()
    templates = await db.list_templates(active_only=active_only)
    responses = []
    for template in templates:
        agent_details = await _resolve_agent_details(db, template.agents or [])
        responses.append(_template_to_response(template, agent_details))
    return responses


@router.get("/api/templates/{template_id}", response_model=ResearchTemplateResponse)
async def get_template(template_id: str):
    """Get a research template."""
    db = Database()
    template = await db.get_template(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    agent_details = await _resolve_agent_details(db, template.agents or [])
    return _template_to_response(template, agent_details)


@router.post("/api/templates", response_model=ResearchTemplateResponse, status_code=201)
async def create_template(request: ResearchTemplateRequest):
    """Create a research template."""
    db = Database()
    existing = await db.get_template(request.id)
    if existing:
        raise HTTPException(status_code=409, detail="Template already exists")

    record = ResearchTemplate(**request.model_dump())
    await db.save_template(record)
    saved = await db.get_template(request.id)
    agent_details = await _resolve_agent_details(db, saved.agents or [])
    return _template_to_response(saved, agent_details)


@router.put("/api/templates/{template_id}", response_model=ResearchTemplateResponse)
async def update_template(template_id: str, request: ResearchTemplateRequest):
    """Update a research template."""
    if template_id != request.id:
        raise HTTPException(status_code=400, detail="Template ID mismatch")

    db = Database()
    existing = await db.get_template(template_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Template not found")

    await db.update_template(template_id, request.model_dump())
    updated = await db.get_template(template_id)
    agent_details = await _resolve_agent_details(db, updated.agents or [])
    return _template_to_response(updated, agent_details)


@router.delete("/api/templates/{template_id}", status_code=204)
async def delete_template(template_id: str):
    """Delete a research template."""
    db = Database()
    deleted = await db.delete_template(template_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Template not found")


@router.post("/api/templates/{template_id}/route", response_model=RouteAgentsResponse)
async def route_template_agents(template_id: str, request: RouteAgentsRequest):
    """Preview dynamic agent routing for a query and template."""
    db = Database()
    template = await db.get_template(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    # Load all active agents from DB for keyword-based routing
    all_agents = await db.list_agents(active_only=True)
    agent_keywords = {a.id: (a.keywords or []) for a in all_agents}

    selected_agents = select_agent_ids(
        query=request.query,
        template_agents=template.agents or [],
        workflow=template.workflow or {},
        agent_keywords=agent_keywords,
    )
    agent_details = await _resolve_agent_details(db, selected_agents)
    tools = sorted({tool for agent in agent_details for tool in agent.tools})
    return RouteAgentsResponse(
        template_id=template_id,
        selected_agents=[agent.id for agent in agent_details],
        agent_details=agent_details,
        tools=tools,
    )
