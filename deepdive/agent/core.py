"""Agent creation and execution — the heart of DeepDive."""

import os
from datetime import datetime
from typing import AsyncGenerator

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend

from agent.prompts import COORDINATION, RESEARCHER, RESEARCH_WORKFLOW
from agent.tools import tavily_search, think_tool
from config import get_settings
from logger import logger

load_dotenv()

# Will be initialized lazily
_agent = None


def _build_agent(model_name: str | None = None):
    """Build the deep research agent."""
    settings = get_settings()
    model_name = model_name or settings.llm_model
    logger.info(f"Building agent with model: {model_name}")

    # LLM
    model = init_chat_model(
        model=f"openai:{model_name}",
        temperature=0.0,
        base_url=settings.openai_base_url,
        api_key=settings.openai_api_key,
    )

    # System prompt
    system_prompt = (
        RESEARCH_WORKFLOW
        + "\n\n"
        + "=" * 60
        + "\n\n"
        + COORDINATION.format(
            max_concurrent=settings.max_concurrent_agents,
            max_iterations=settings.max_iterations,
        )
    )

    # Sub-agent
    sub_agent = {
        "name": "research-agent",
        "description": "Delegate research to this sub-agent. One topic at a time.",
        "system_prompt": RESEARCHER.format(date=datetime.now().strftime("%Y-%m-%d")),
        "tools": [tavily_search, think_tool],
    }

    # Filesystem backend for report output
    backend = CompositeBackend(
        default=FilesystemBackend(root_dir="./data", virtual_mode=True),
        routes={"/memory/": StateBackend()},
    )

    return create_deep_agent(
        model=model,
        tools=[tavily_search, think_tool],
        system_prompt=system_prompt,
        subagents=[sub_agent],
        backend=backend,
    )


async def run_research(
    query: str,
    model: str | None = None,
    depth: str = "standard",
) -> AsyncGenerator[dict, None]:
    """Run a research task and yield progress events.

    Yields dicts with keys: stage, message, agent, report, quality_score
    """
    logger.info(f"Starting research: query={query[:50]}..., model={model}, depth={depth}")
    agent = _build_agent(model)

    yield {"stage": "planning", "message": "正在构建研究 Agent..."}

    # Invoke agent
    result = agent.invoke(
        {"messages": [{"role": "user", "content": query}]},
    )

    yield {"stage": "searching", "message": "正在执行研究..."}

    # Extract report from result
    messages = result.get("messages", [])
    report = ""
    for msg in reversed(messages):
        if hasattr(msg, "content") and isinstance(msg.content, str):
            if len(msg.content) > 200:  # Likely the report
                report = msg.content
                break

    yield {"stage": "synthesizing", "message": "正在整合研究结果..."}

    # TODO: Add quality evaluation agent here
    quality_score = None

    yield {
        "stage": "completed",
        "message": "研究完成",
        "report": report,
        "quality_score": quality_score,
    }
