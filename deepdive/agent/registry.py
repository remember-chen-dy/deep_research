"""Template and agent registry for dynamic research teams.

定义：
- 7 个默认 Agent（网页/学术/引用/代码/基准/市场/数据）
- 4 个研究模板（通用/论文/技术选型/市场分析）
- 关键词路由逻辑
- Agent/Template 配置构建
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from agent.prompts import RESEARCHER
from agent.tools import (
    arxiv_search,
    benchmark_search,
    data_analysis,
    github_search,
    news_search,
    scholar_search,
    tavily_search,
    think_tool,
)


# ─── 工具注册表 ────────────────────────────────────────

TOOL_REGISTRY = {
    "tavily_search": tavily_search,
    "think_tool": think_tool,
    "arxiv_search": arxiv_search,
    "scholar_search": scholar_search,
    "github_search": github_search,
    "benchmark_search": benchmark_search,
    "news_search": news_search,
    "data_analysis": data_analysis,
}


# ─── Agent 定义 ────────────────────────────────────────

@dataclass(frozen=True)
class DefaultAgent:
    id: str
    name: str
    description: str
    system_prompt: str
    tools: list[str]
    keywords: list[str]


DEFAULT_AGENTS = {
    "web-researcher": DefaultAgent(
        id="web-researcher",
        name="网页研究员",
        description="搜索通用网页资料，整理事实、背景和来源。",
        system_prompt=RESEARCHER,
        tools=["tavily_search", "think_tool"],
        keywords=["最新", "是什么", "背景", "趋势", "资料", "新闻"],
    ),
    "academic-researcher": DefaultAgent(
        id="academic-researcher",
        name="学术研究员",
        description="检索论文、预印本和学术综述，提炼研究脉络。",
        system_prompt=(
            RESEARCHER
            + "\n\n## 学术研究专用指令\n"
            "- 优先使用 arxiv_search 搜索论文\n"
            "- 使用 scholar_search 搜索引用和综述\n"
            "- 记录每篇论文的标题、作者、年份、关键发现\n"
            "- 评估论文的方法论质量和局限性\n"
            "- 关注预印本与已发表版本的差异"
        ),
        tools=["arxiv_search", "scholar_search", "think_tool"],
        keywords=["论文", "学术", "文献", "综述", "paper", "arxiv", "citation", "方法"],
    ),
    "citation-checker": DefaultAgent(
        id="citation-checker",
        name="引用核查员",
        description="检查来源可靠性、引用覆盖和关键事实是否有出处。",
        system_prompt=(
            RESEARCHER
            + "\n\n## 引用核查专用指令\n"
            "- 优先使用 scholar_search 验证引用\n"
            "- 检查每个关键声明是否有可靠来源支撑\n"
            "- 标注来源的可信度等级（高/中/低）\n"
            "- 识别可能的偏见或利益冲突\n"
            "- 核实数据的时效性"
        ),
        tools=["scholar_search", "tavily_search", "think_tool"],
        keywords=["引用", "来源", "证据", "reference", "citation", "可信"],
    ),
    "code-researcher": DefaultAgent(
        id="code-researcher",
        name="代码研究员",
        description="调研开源项目、框架生态、工程实践和维护状态。",
        system_prompt=(
            RESEARCHER
            + "\n\n## 代码调研专用指令\n"
            "- 优先使用 github_search 搜索仓库\n"
            "- 关注：star 数、最近提交、issue 活跃度、文档质量\n"
            "- 评估生态系统成熟度和社区支持\n"
            "- 对比不同方案的 API 设计和学习曲线\n"
            "- 检查许可证兼容性"
        ),
        tools=["github_search", "tavily_search", "think_tool"],
        keywords=["技术", "框架", "代码", "开源", "github", "repo", "sdk", "架构"],
    ),
    "benchmark-analyzer": DefaultAgent(
        id="benchmark-analyzer",
        name="基准分析员",
        description="对比性能、成本、可扩展性、成熟度和选型风险。",
        system_prompt=(
            RESEARCHER
            + "\n\n## 基准分析专用指令\n"
            "- 优先使用 benchmark_search 搜索评测数据\n"
            "- 使用 data_analysis 记录结构化对比数据\n"
            "- 关注测试环境、样本量、统计显著性\n"
            "- 识别 benchmark 中的偏差或不公平比较\n"
            "- 提供成本效益分析"
        ),
        tools=["benchmark_search", "tavily_search", "data_analysis", "think_tool"],
        keywords=["性能", "benchmark", "对比", "成本", "吞吐", "延迟", "选型"],
    ),
    "market-researcher": DefaultAgent(
        id="market-researcher",
        name="市场研究员",
        description="跟踪市场新闻、行业动态、公司动作和竞争格局。",
        system_prompt=(
            RESEARCHER
            + "\n\n## 市场研究专用指令\n"
            "- 优先使用 news_search 搜索最新市场动态\n"
            "- 关注：市场规模、增长率、主要玩家、融资事件\n"
            "- 分析竞争格局和市场份额\n"
            "- 识别行业趋势和潜在风险\n"
            "- 提供可操作的市场洞察"
        ),
        tools=["news_search", "tavily_search", "think_tool"],
        keywords=["市场", "行业", "竞品", "公司", "融资", "增长", "份额", "商业"],
    ),
    "data-analyst": DefaultAgent(
        id="data-analyst",
        name="数据分析员",
        description="抽取数字指标，分析趋势、规模、增长和结构化证据。",
        system_prompt=(
            RESEARCHER
            + "\n\n## 数据分析专用指令\n"
            "- 使用 data_analysis 记录结构化数据\n"
            "- 关注定量指标：市场规模、增长率、百分比\n"
            "- 创建对比表格和数据摘要\n"
            "- 验证数据的来源和时效性\n"
            "- 提供数据可视化的文字描述"
        ),
        tools=["tavily_search", "news_search", "data_analysis", "think_tool"],
        keywords=["数据", "规模", "增长率", "统计", "份额", "图表", "预测"],
    ),
}


# ─── 模板定义 ──────────────────────────────────────────

DEFAULT_TEMPLATES: list[dict[str, Any]] = [
    {
        "id": "general",
        "name": "通用研究",
        "description": "适合开放问题、背景调研、趋势梳理和资料汇总。",
        "agents": ["web-researcher"],
        "system_prompt": (
            "你是一位专业的通用研究分析师。请对用户的问题进行全面深入的调研。\n\n"
            "## 要求\n"
            "- 覆盖问题的各个维度\n"
            "- 提供最新的信息和数据\n"
            "- 引用可靠的来源\n"
            "- 给出清晰的结论和建议"
        ),
        "workflow": {
            "mode": "general",
            "routing": "auto",
            "max_agents": 2,
            "default_agents": ["web-researcher"],
            "optional_agents": ["academic-researcher", "code-researcher", "market-researcher", "data-analyst"],
            "stages": ["plan", "route_agents", "search", "think", "synthesize", "verify"],
            "critique_iterations": 2,
        },
    },
    {
        "id": "paper",
        "name": "论文研究",
        "description": "面向论文综述、研究问题、方法比较和引用核查。",
        "agents": ["academic-researcher", "citation-checker"],
        "system_prompt": (
            "你是一位学术研究专家。请对用户的研究课题进行系统的文献调研。\n\n"
            "## 输出要求\n"
            "### 结构\n"
            "1. 研究背景与问题定义\n"
            "2. 文献综述（按主题/时间/方法分类）\n"
            "3. 关键发现与研究趋势\n"
            "4. 方法论比较\n"
            "5. 研究空白与未来方向\n"
            "6. 结论\n\n"
            "### 引用规范\n"
            "- 每个关键声明必须有 [编号] 引用\n"
            "- 引用格式: [编号] 作者. 标题. 年份. URL\n"
            "- 优先引用高影响力论文（高被引、顶刊/顶会）\n"
            "- 标注预印本与已发表版本"
        ),
        "workflow": {
            "mode": "academic",
            "routing": "auto",
            "max_agents": 3,
            "default_agents": ["academic-researcher", "citation-checker"],
            "optional_agents": ["data-analyst"],
            "stages": ["plan", "literature_search", "citation_check", "synthesize", "verify"],
            "critique_iterations": 3,
        },
    },
    {
        "id": "tech_stack",
        "name": "技术选型",
        "description": "适合框架、架构、工具链和工程方案对比。",
        "agents": ["code-researcher", "benchmark-analyzer"],
        "system_prompt": (
            "你是一位资深技术架构师。请对用户的技术选型问题进行全面对比分析。\n\n"
            "## 输出要求\n"
            "### 对比维度\n"
            "1. 功能特性对比表\n"
            "2. 性能基准数据\n"
            "3. 生态系统成熟度（社区、文档、插件）\n"
            "4. 学习曲线与开发效率\n"
            "5. 运维成本与可扩展性\n"
            "6. 许可证与商业模式\n\n"
            "### 推荐格式\n"
            "- 给出明确的推荐方案\n"
            "- 说明推荐理由和适用场景\n"
            "- 列出备选方案及其优势\n"
            "- 提供迁移/采用建议"
        ),
        "workflow": {
            "mode": "technology",
            "routing": "auto",
            "max_agents": 3,
            "default_agents": ["code-researcher", "benchmark-analyzer"],
            "optional_agents": ["web-researcher"],
            "stages": ["plan", "repo_scan", "benchmark_compare", "risk_analysis", "recommend"],
            "critique_iterations": 2,
        },
    },
    {
        "id": "market",
        "name": "市场分析",
        "description": "适合行业趋势、竞品分析、市场规模和商业判断。",
        "agents": ["market-researcher", "data-analyst"],
        "system_prompt": (
            "你是一位资深市场分析师。请对用户的市场问题进行深入分析。\n\n"
            "## 输出要求\n"
            "### 分析框架\n"
            "1. 市场概况（规模、增长率、发展阶段）\n"
            "2. 竞争格局（主要玩家、市场份额、竞争策略）\n"
            "3. 行业趋势（技术变革、政策影响、消费趋势）\n"
            "4. 机会与风险分析\n"
            "5. 数据支撑（关键指标、图表描述）\n\n"
            "### 建议格式\n"
            "- 给出可操作的市场进入/投资建议\n"
            "- 量化风险和回报\n"
            "- 提供时间节点和里程碑建议"
        ),
        "workflow": {
            "mode": "market",
            "routing": "auto",
            "max_agents": 3,
            "default_agents": ["market-researcher", "data-analyst"],
            "optional_agents": ["web-researcher"],
            "stages": ["plan", "news_scan", "competitor_map", "data_analysis", "synthesize"],
            "critique_iterations": 2,
        },
    },
]


# ─── 辅助函数 ──────────────────────────────────────────

def get_agent_name(agent_id: str) -> str:
    """Look up Chinese name for an agent ID. Returns the ID itself if not found."""
    agent = DEFAULT_AGENTS.get(agent_id)
    return agent.name if agent else agent_id


def get_agent_meta(agent_id: str) -> dict[str, str] | None:
    """Return agent metadata dict (id, name, description) for frontend display."""
    agent = DEFAULT_AGENTS.get(agent_id)
    if not agent:
        return None
    return {
        "id": agent.id,
        "name": agent.name,
        "description": agent.description,
        "tools": list(agent.tools),
    }


def resolve_tool_names(tool_names: list[str]):
    return [TOOL_REGISTRY[name] for name in tool_names if name in TOOL_REGISTRY]


def default_agent_payload(agent_id: str) -> dict[str, Any] | None:
    agent = DEFAULT_AGENTS.get(agent_id)
    if not agent:
        return None
    return {
        "id": agent.id,
        "name": agent.name,
        "description": agent.description,
        "system_prompt": agent.system_prompt,
        "tools": list(agent.tools),
        "is_active": True,
    }


def default_template_payload(template_id: str) -> dict[str, Any] | None:
    for template in DEFAULT_TEMPLATES:
        if template["id"] == template_id:
            return dict(template)
    return None


def select_agent_ids(
    query: str,
    template_agents: list[str],
    workflow: dict[str, Any] | None = None,
    agent_keywords: dict[str, list[str]] | None = None,
) -> list[str]:
    """Select agent IDs for a research query using keyword-based routing.

    Args:
        query: The user's research query.
        template_agents: Default agent IDs from the template.
        workflow: Workflow config with routing mode, optional agents, max_agents.
        agent_keywords: Mapping of agent_id → keyword list (from DB).
                        Falls back to DEFAULT_AGENTS if not provided.
    """
    workflow = workflow or {}
    routing = workflow.get("routing", "auto")
    default_agents = workflow.get("default_agents") or template_agents
    optional_agents = workflow.get("optional_agents") or []
    max_agents = int(workflow.get("max_agents") or max(len(default_agents), 1))

    selected = list(dict.fromkeys(default_agents))
    if routing != "auto":
        return selected[:max_agents]

    # Build keyword source: DB-provided > hardcoded defaults
    kw_source: dict[str, list[str]] = {}
    for agent_id in optional_agents:
        if agent_keywords and agent_id in agent_keywords:
            kw_source[agent_id] = agent_keywords[agent_id]
        else:
            agent = DEFAULT_AGENTS.get(agent_id)
            if agent:
                kw_source[agent_id] = agent.keywords

    normalized_query = query.lower()
    for agent_id, keywords in kw_source.items():
        if any(keyword.lower() in normalized_query for keyword in keywords):
            selected.append(agent_id)

    return list(dict.fromkeys(selected))[:max_agents]


def build_subagent_config(agent_payload: dict[str, Any]) -> dict[str, Any]:
    prompt_template = agent_payload.get("system_prompt") or RESEARCHER
    prompt = prompt_template.format(date=datetime.now().strftime("%Y-%m-%d"))
    tools = resolve_tool_names(agent_payload.get("tools") or ["tavily_search", "think_tool"])
    return {
        "name": agent_payload["id"],
        "description": agent_payload.get("description") or agent_payload.get("name") or agent_payload["id"],
        "system_prompt": prompt,
        "tools": tools,
    }
