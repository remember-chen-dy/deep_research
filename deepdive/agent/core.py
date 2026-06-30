"""Agent creation and execution — the heart of DeepDive.

集成：
1. SearchRouter — 多源检索 + 语义缓存
2. CritiqueAgent — 迭代式自我纠错（RubricMiddleware）
3. SubAgentMiddleware — 动态任务拆分
"""

import asyncio
import queue
import threading
from datetime import datetime
from typing import AsyncGenerator

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langsmith import traceable

from deepagents import create_deep_agent, RubricMiddleware
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend

from agent.prompts import COORDINATION, RESEARCHER, RESEARCH_WORKFLOW
from agent.registry import build_subagent_config, get_agent_meta, get_agent_name, resolve_tool_names
from agent.tools import tavily_search, think_tool, _run_tavily_search
from agent.search_router import get_search_router
from agent.critique import get_critique_agent, build_improvement_instructions, CRITIQUE_SYSTEM_PROMPT
from config import get_settings
from logger import logger


# ─── 增强搜索工具（集成 SearchRouter）────────────────────

async def _cached_search(query: str, max_results: int = 3, topic: str = "general") -> str:
    """带语义缓存的搜索（SearchRouter 自动路由 + 缓存）"""
    router = get_search_router()
    return await router.search(
        query=query,
        search_func=_run_tavily_search,
        max_results=max_results,
    )


@traceable(name="build_agent")
def build_agent(
    model_name: str | None = None,
    agent_payloads: list[dict] | None = None,
    template_prompt: str | None = None,
    workflow: dict | None = None,
    enable_critique: bool = True,
):
    """Build the deep research agent using deepagents framework.

    Args:
        model_name: LLM model name
        agent_payloads: Agent configs from DB
        template_prompt: Template-specific system prompt
        workflow: Workflow config
        enable_critique: 是否启用 RubricMiddleware 自我纠错
    """
    settings = get_settings()
    model_name = model_name or settings.llm_model
    logger.info(f"[build_agent] 构建代理: model={model_name}")
    workflow = workflow or {}

    model = init_chat_model(
        model=f"openai:{model_name}",
        temperature=0.0,
        base_url=settings.openai_base_url,
        api_key=settings.openai_api_key,
        timeout=120,
        max_retries=2,
    )

    # ─── 系统 prompt ───
    system_prompt = (
        RESEARCH_WORKFLOW
        + "\n\n"
        + "=" * 60
        + "\n\n"
        + COORDINATION.format(
            max_concurrent=workflow.get("max_agents") or settings.max_concurrent_agents,
            max_iterations=workflow.get("max_iterations") or settings.max_iterations,
        )
    )
    if template_prompt:
        system_prompt += "\n\n# Template Instructions\n" + template_prompt
    if workflow.get("stages"):
        system_prompt += "\n\n# Template Workflow\n" + " → ".join(workflow["stages"])

    # ─── 子代理配置 ───
    if agent_payloads:
        subagents = [build_subagent_config(agent_payload) for agent_payload in agent_payloads]
        tool_names = sorted({
            tool_name
            for agent_payload in agent_payloads
            for tool_name in agent_payload.get("tools", [])
        })
        top_level_tools = resolve_tool_names(tool_names) or [tavily_search, think_tool]
    else:
        subagents = [{
            "name": "research-agent",
            "description": "Delegate research to this sub-agent. One topic at a time.",
            "system_prompt": RESEARCHER.format(date=datetime.now().strftime("%Y-%m-%d")),
            "tools": [tavily_search, think_tool],
        }]
        top_level_tools = [tavily_search, think_tool]

    # ─── RubricMiddleware（自我纠错）───
    middleware = []
    if enable_critique:
        critique_model = init_chat_model(
            model=f"openai:{settings.critique_model}",
            temperature=0.0,
            base_url=settings.openai_base_url,
            api_key=settings.openai_api_key,
            timeout=120,
            max_retries=2,
        )
        rubric = RubricMiddleware(
            model=critique_model,
            system_prompt=CRITIQUE_SYSTEM_PROMPT,
            max_iterations=workflow.get("critique_iterations", 3),
            on_evaluation=lambda eval: logger.info(
                f"[Critique] 评审结果: pass={eval.passed}, "
                f"score={eval.overall_score}, "
                f"issues={len(eval.issues)}"
            ),
        )
        middleware.append(rubric)
        logger.info("[build_agent] 已启用 RubricMiddleware (自我纠错)")

    # ─── 后端 ───
    backend = CompositeBackend(
        default=FilesystemBackend(root_dir="./data", virtual_mode=True),
        routes={"/memory/": StateBackend()},
    )

    # ─── 创建代理 ───
    agent = create_deep_agent(
        model=model,
        tools=top_level_tools,
        system_prompt=system_prompt,
        subagents=subagents,
        middleware=middleware,
        backend=backend,
    )

    logger.info(
        f"[build_agent] 代理构建完成: "
        f"subagents={len(subagents)}, "
        f"tools={len(top_level_tools)}, "
        f"middleware={len(middleware)}, "
        f"critique={enable_critique}"
    )

    return agent


def _extract_updates(chunk_data: dict, agent_map: dict[str, str] | None = None) -> list[dict]:
    """Extract meaningful progress events from a stream chunk's data.

    Args:
        chunk_data: The 'data' field from a LangGraph stream chunk.
        agent_map: Mapping of agent_id → agent_name for display.
    """
    events = []
    agent_map = agent_map or {}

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
                            "agent_name": agent_map.get(node_name, node_name),
                        })
                    elif name == "tavily_search":
                        q = args.get("query", "")
                        events.append({
                            "stage": "searching",
                            "message": f"🔍 搜索: {q}",
                            "agent": node_name,
                            "agent_name": agent_map.get(node_name, node_name),
                        })
                    elif name == "think_tool":
                        refl = args.get("reflection", "")[:200]
                        events.append({
                            "stage": "evaluating",
                            "message": f"💭 思考: {refl}",
                            "agent": node_name,
                            "agent_name": agent_map.get(node_name, node_name),
                        })
                    elif name == "write_file":
                        path = args.get("path", args.get("file_path", ""))
                        events.append({
                            "stage": "synthesizing",
                            "message": f"📝 写入文件: {path}",
                            "agent": node_name,
                            "agent_name": agent_map.get(node_name, node_name),
                        })
                    elif name == "write_todos":
                        events.append({
                            "stage": "planning",
                            "message": "📋 更新研究计划",
                            "agent": node_name,
                            "agent_name": agent_map.get(node_name, node_name),
                        })
                    else:
                        events.append({
                            "stage": "searching",
                            "message": f"🔧 调用工具: {name}",
                            "agent": node_name,
                            "agent_name": agent_map.get(node_name, node_name),
                        })

                content = getattr(msg, "content", "")
                if content and len(content.strip()) > 0:
                    preview = content[:200].replace("\n", " ")
                    events.append({
                        "stage": "synthesizing",
                        "message": f"🤖 {preview}...",
                        "agent": node_name,
                        "agent_name": agent_map.get(node_name, node_name),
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
                        "agent_name": agent_map.get(node_name, node_name),
                    })
                elif name == "think_tool":
                    events.append({
                        "stage": "evaluating",
                        "message": "✅ 反思完成",
                        "agent": node_name,
                        "agent_name": agent_map.get(node_name, node_name),
                    })
                elif name == "task":
                    events.append({
                        "stage": "searching",
                        "message": f"✅ 子代理完成: {preview}...",
                        "agent": node_name,
                        "agent_name": agent_map.get(node_name, node_name),
                    })
                elif name == "write_file":
                    events.append({
                        "stage": "synthesizing",
                        "message": "✅ 文件已保存",
                        "agent": node_name,
                        "agent_name": agent_map.get(node_name, node_name),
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
    last_agent: str = "main"
    last_step: str = "unknown"
    try:
        for chunk in agent.stream(
            input_data,
            stream_mode="updates",
            subgraphs=True,
            version="v2",
        ):
            if cancel_event and cancel_event.is_set():
                break
            if isinstance(chunk, dict):
                ns = chunk.get("ns", [])
                if ns:
                    last_agent = ns[-1]
                data = chunk.get("data", {})
                if isinstance(data, dict):
                    keys = list(data.keys())
                    if keys:
                        last_step = keys[0]
            q.put(chunk)
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        q.put({
            "_error": str(e),
            "_agent": last_agent,
            "_step": last_step,
            "_traceback": tb,
        })
    finally:
        q.put(_SENTINEL)


@traceable(name="run_research")
async def run_research(
    query: str,
    model: str | None = None,
    depth: str = "standard",
    research_type: str = "general",
    agent_payloads: list[dict] | None = None,
    template_prompt: str | None = None,
    workflow: dict | None = None,
    cancel_event: threading.Event | None = None,
    enable_critique: bool = True,
) -> AsyncGenerator[dict, None]:
    """Run a research task and stream every step via SSE.

    集成：
    - SearchRouter 多源检索 + 语义缓存
    - RubricMiddleware 迭代式自我纠错
    - SubAgentMiddleware 动态任务拆分
    """
    logger.info(f"[run_research] 开始: query={query[:50]}..., model={model}, type={research_type}")

    yield {"stage": "planning", "message": "正在分析研究需求..."}

    if cancel_event and cancel_event.is_set():
        yield {"stage": "cancelled", "message": "研究已停止", "cancelled": True}
        return

    # 构建 agent_id → agent_name 映射
    agent_map: dict[str, str] = {}
    if agent_payloads:
        for ap in agent_payloads:
            agent_map[ap["id"]] = ap.get("name", ap["id"])
        team = "、".join(ap.get("name", ap["id"]) for ap in agent_payloads)
        yield {"stage": "planning", "message": f"已选择研究团队: {team}"}
        yield {
            "stage": "team_info",
            "message": "团队信息",
            "team": [
                {"id": ap["id"], "name": ap.get("name", ap["id"]), "description": ap.get("description", ""), "tools": ap.get("tools", [])}
                for ap in agent_payloads
            ],
        }

    # 从向量数据库检索相似历史结果
    yield {"stage": "planning", "message": "检查向量数据库缓存..."}
    router = get_search_router()
    cached = await router.vector_store.search(query, top_k=3)
    if cached:
        yield {"stage": "searching", "message": "🎯 向量缓存命中！注入历史研究作为参考"}

    if cached:
        yield {"stage": "planning", "message": "缓存作为参考材料，启动研究代理..."}
    else:
        yield {"stage": "planning", "message": "缓存未命中，启动研究代理..."}

    # 构建代理（含 RubricMiddleware）
    agent = build_agent(
        model_name=model,
        agent_payloads=agent_payloads,
        template_prompt=template_prompt,
        workflow=workflow,
        enable_critique=enable_critique,
    )

    yield {"stage": "planning", "message": "研究代理已启动，开始执行..."}

    if cancel_event and cancel_event.is_set():
        yield {"stage": "cancelled", "message": "研究已停止", "cancelled": True}
        return

    # Queue bridge: sync generator → async generator
    q: queue.Queue = queue.Queue()
    if cached:
        cache_content = cached[:8000] if len(cached) > 8000 else cached
        user_message = (
            "以下是与当前查询相关的历史研究片段，请将其作为参考资料。"
            "注意这些片段的时间范围和信息可能不完全匹配当前查询，"
            "请自行判断相关性：如果信息有用就引用，如果时间范围或内容不匹配就忽略并重新搜索。"
            "跳过已有信息的重复搜索，仅补充缺失或需要更新的内容，"
            "最终输出一份完整的、针对当前查询的最终报告。\n\n"
            "--- 历史研究片段 ---\n"
            f"{cache_content}\n"
            "--- 历史研究片段结束 ---\n\n"
            f"用户当前查询：{query}"
        )
        input_data = {"messages": [HumanMessage(content=user_message)]}
    else:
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
            agent = chunk.get("_agent", "unknown")
            step = chunk.get("_step", "unknown")
            tb = chunk.get("_traceback", "")
            error_msg = f"❌ 错误: {chunk['_error']}\n📍 位置: Agent={agent}, Step={step}"
            logger.error(f"[run_research] Agent 执行失败: agent={agent}, step={step}\n{tb}")
            yield {"stage": "error", "message": error_msg}
            break

        ns = chunk.get("ns", []) if isinstance(chunk, dict) else []
        chunk_data = chunk.get("data", {}) if isinstance(chunk, dict) else {}
        agent_label = ns[-1] if ns else "main"

        events = _extract_updates(chunk_data, agent_map)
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

    # 提取最终报告 — 使用 LangChain Markdown 加载器读取 /final_report.md
    import os as _os
    report = ""
    report_file = _os.path.join(_os.getcwd(), "data", "final_report.md")
    logger.info(f"[run_research] 尝试从 {report_file} 读取报告")
    try:
        if _os.path.exists(report_file):
            report = router.chunker.load_markdown_file(report_file)
            logger.info(f"[run_research] 通过 LangChain MD 加载器读取报告, 长度: {len(report)}")
    except Exception as e:
        logger.warning(f"[run_research] LangChain MD 加载失败，尝试原始读取: {e}")
        try:
            with open(report_file, "r", encoding="utf-8") as f:
                report = f.read()
            logger.info(f"[run_research] 原始读取报告成功, 长度: {len(report)}")
        except Exception as e2:
            logger.warning(f"[run_research] 原始读取也失败: {e2}")

    if not report:
        for msg in reversed(final_messages):
            content = getattr(msg, "content", None)
            msg_type = getattr(msg, "type", "")
            if content and msg_type == "ai" and len(content) > 100:
                report = content
                break

    if not report:
        report = "研究完成，但未能提取到报告内容。"

    # 文档切分 → 向量化 → 写入向量数据库
    try:
        chunks = router.chunker.split_search_results(report)
        await router.vector_store.store(query, chunks, report)
        logger.info(f"[run_research] 已将 {len(chunks)} 个 chunk 写入向量数据库")
    except Exception as e:
        logger.warning(f"[run_research] 向量存储失败: {e}")

    logger.info(f"[run_research] 完成, report length: {len(report)}")

    yield {
        "stage": "completed",
        "message": "研究完成",
        "report": report,
        "quality_score": None,
    }
