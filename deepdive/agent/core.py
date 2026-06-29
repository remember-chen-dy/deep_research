"""Agent creation and execution — the heart of DeepDive."""

import asyncio
import queue
import threading
from datetime import datetime
from typing import AsyncGenerator

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langsmith import traceable

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend

from agent.prompts import COORDINATION, RESEARCHER, RESEARCH_WORKFLOW
from agent.tools import tavily_search, think_tool
from config import get_settings
from logger import logger

load_dotenv()


@traceable(name="build_agent")
def build_agent(model_name: str | None = None):
    """Build the deep research agent using deepagents framework."""
    settings = get_settings()
    model_name = model_name or settings.llm_model
    logger.info(f"Building agent with model: {model_name}")

    model = init_chat_model(
        model=f"openai:{model_name}",
        temperature=0.0,
        base_url=settings.openai_base_url,
        api_key=settings.openai_api_key,
    )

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

    sub_agent = {
        "name": "research-agent",
        "description": "Delegate research to this sub-agent. One topic at a time.",
        "system_prompt": RESEARCHER.format(date=datetime.now().strftime("%Y-%m-%d")),
        "tools": [tavily_search, think_tool],
    }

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


def _extract_updates(chunk_data: dict) -> list[dict]:
    """Extract meaningful progress events from a stream chunk's data."""
    events = []

    for node_name, node_update in chunk_data.items():
        if not isinstance(node_update, dict):
            continue

        messages = node_update.get("messages", [])
        for msg in messages:
            msg_type = getattr(msg, "type", None)

            # Tool call from AI
            if msg_type == "ai":
                tool_calls = getattr(msg, "tool_calls", [])
                for tc in tool_calls:
                    name = tc.get("name", "")
                    args = tc.get("args", {})
                    logger.info(f"Tool call: {name} with args: {args}")
                    if name == "task":
                        desc = args.get("description", args.get("task", ""))
                        events.append({
                            "stage": "searching",
                            "message": f"📋 委派子代理: {desc}",
                            "agent": node_name,
                        })
                    elif name == "tavily_search":
                        q = args.get("query", "")
                        events.append({
                            "stage": "searching",
                            "message": f"🔍 搜索: {q}",
                            "agent": node_name,
                        })
                    elif name == "think_tool":
                        refl = args.get("reflection", "")[:200]
                        events.append({
                            "stage": "evaluating",
                            "message": f"💭 思考: {refl}",
                            "agent": node_name,
                        })
                    elif name == "write_file":
                        path = args.get("path", args.get("file_path", ""))
                        events.append({
                            "stage": "synthesizing",
                            "message": f"📝 写入文件: {path}",
                            "agent": node_name,
                        })
                    elif name == "write_todos":
                        events.append({
                            "stage": "planning",
                            "message": "📋 更新研究计划",
                            "agent": node_name,
                        })
                    else:
                        events.append({
                            "stage": "searching",
                            "message": f"🔧 调用工具: {name}",
                            "agent": node_name,
                        })

                content = getattr(msg, "content", "")
                if content and len(content.strip()) > 0:
                    preview = content[:200].replace("\n", " ")
                    events.append({
                        "stage": "synthesizing",
                        "message": f"🤖 {preview}...",
                        "agent": node_name,
                    })

            # Tool result
            elif msg_type == "tool":
                name = getattr(msg, "name", "")
                content = getattr(msg, "content", "")
                preview = content[:150].replace("\n", " ") if content else ""

                if name == "tavily_search":
                    events.append({
                        "stage": "searching",
                        "message": f"✅ 搜索完成: {preview}...",
                        "agent": node_name,
                    })
                elif name == "think_tool":
                    events.append({
                        "stage": "evaluating",
                        "message": "✅ 反思完成",
                        "agent": node_name,
                    })
                elif name == "task":
                    events.append({
                        "stage": "searching",
                        "message": f"✅ 子代理完成: {preview}...",
                        "agent": node_name,
                    })
                elif name == "write_file":
                    events.append({
                        "stage": "synthesizing",
                        "message": "✅ 文件已保存",
                        "agent": node_name,
                    })

    return events


_SENTINEL = object()


def _stream_worker(
    agent,
    input_data,
    q: queue.Queue,
    cancel_event: threading.Event | None = None,
):
    """Run sync agent.stream() in a thread, push chunks to queue."""
    try:
        for chunk in agent.stream(
            input_data,
            stream_mode="updates",
            subgraphs=True,
            version="v2",
        ):
            if cancel_event and cancel_event.is_set():
                break
            q.put(chunk)
    except Exception as e:
        q.put({"_error": str(e)})
    finally:
        q.put(_SENTINEL)


@traceable(name="run_research")
async def run_research(
    query: str,
    model: str | None = None,
    depth: str = "standard",
    research_type: str = "general",
    cancel_event: threading.Event | None = None,
) -> AsyncGenerator[dict, None]:
    """Run a research task and stream every step via SSE."""
    logger.info(f"Starting research: query={query[:50]}..., model={model}, depth={depth}, type={research_type}")

    yield {"stage": "planning", "message": "正在分析研究需求..."}

    if cancel_event and cancel_event.is_set():
        yield {"stage": "cancelled", "message": "研究已停止", "cancelled": True}
        return

    agent = build_agent(model_name=model)

    yield {"stage": "planning", "message": "研究代理已启动，开始执行..."}

    if cancel_event and cancel_event.is_set():
        yield {"stage": "cancelled", "message": "研究已停止", "cancelled": True}
        return

    # Queue bridge: sync generator → async generator
    q: queue.Queue = queue.Queue()
    input_data = {"messages": [HumanMessage(content=query)]}

    thread = threading.Thread(target=_stream_worker, args=(agent, input_data, q, cancel_event), daemon=True)
    thread.start()

    final_messages = []

    while True:
        if cancel_event and cancel_event.is_set():
            yield {"stage": "cancelled", "message": "研究已停止", "cancelled": True}
            return

        try:
            chunk = await asyncio.to_thread(q.get, True, 0.5)
        except queue.Empty:
            continue

        if chunk is _SENTINEL:
            break

        if isinstance(chunk, dict) and "_error" in chunk:
            yield {"stage": "error", "message": f"❌ 错误: {chunk['_error']}"}
            break

        ns = chunk.get("ns", []) if isinstance(chunk, dict) else []
        chunk_data = chunk.get("data", {}) if isinstance(chunk, dict) else {}
        agent_label = ns[-1] if ns else "main"

        events = _extract_updates(chunk_data)
        for ev in events:
            if agent_label != "main":
                ev["message"] = f"[{agent_label}] {ev['message']}"
            logger.info(f"Stream event: {ev['message']}")
            yield ev

        # Collect messages for final report
        if isinstance(chunk_data, dict):
            for node_update in chunk_data.values():
                if isinstance(node_update, dict):
                    final_messages.extend(node_update.get("messages", []))

    if cancel_event and cancel_event.is_set():
        yield {"stage": "cancelled", "message": "研究已停止", "cancelled": True}
        return

    # Extract final report
    report = ""
    for msg in reversed(final_messages):
        content = getattr(msg, "content", None)
        msg_type = getattr(msg, "type", "")
        if content and msg_type == "ai" and len(content) > 100:
            report = content
            break

    if not report:
        report = "研究完成，但未能提取到报告内容。"

    logger.info(f"Research completed, report length: {len(report)}")

    yield {
        "stage": "completed",
        "message": "研究完成",
        "report": report,
        "quality_score": None,
    }
