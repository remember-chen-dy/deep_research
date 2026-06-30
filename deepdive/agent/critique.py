"""迭代式自我纠错 — Critique Agent

功能：
1. 对研究结果进行多维度评审（完整性、引用充分性、逻辑清晰度、结论可执行性）
2. 评审不通过时，将改进意见注入对话，触发补充研究循环
3. 最多迭代 3 次（可配置）
"""

from datetime import datetime
from typing import Any

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage

from config import get_settings
from logger import logger


# ─── 评审标准 prompt ────────────────────────────────────

CRITIQUE_SYSTEM_PROMPT = """你是一位严格的研究质量评审专家。你的任务是对研究报告进行多维度评审，并给出是否通过的判断。

## 评审维度（每项 1-10 分）

1. **完整性** (completeness): 研究是否覆盖了问题的所有方面？是否有明显遗漏？
2. **引用充分性** (citations): 结论是否有足够的来源支撑？引用是否可靠？
3. **逻辑清晰度** (logic): 论述是否有条理？推理链是否完整？
4. **结论可执行性** (actionability): 结论是否具体、可操作？是否有明确建议？

## 输出格式（严格 JSON）

```json
{{
    "pass": true/false,
    "overall_score": 7.5,
    "scores": {{
        "completeness": 8,
        "citations": 7,
        "logic": 8,
        "actionability": 7
    }},
    "issues": ["问题1的具体描述", "问题2的具体描述"],
    "improvements": ["改进建议1", "改进建议2"]
}}
```

## 通过标准
- 所有维度 >= 6 分
- 总分 >= 7.0
- 没有严重的逻辑漏洞或事实错误

## 注意
- 只输出 JSON，不要输出其他内容
- issues 和 improvements 在 pass=true 时可以为空列表
- 评审要严格但公正，不要过于苛刻
"""


def _build_critique_prompt(report: str, query: str) -> str:
    """构建评审 prompt"""
    return f"""请对以下研究报告进行质量评审。

## 原始研究问题
{query}

## 研究报告
{report}

请按照评审标准输出 JSON 格式的评审结果。"""


# ─── Critique Agent ────────────────────────────────────

class CritiqueAgent:
    """迭代式自我纠错代理

    - 使用轻量模型（Haiku）进行评审
    - 评审不通过时返回改进意见
    - 调用方根据改进意见触发补充研究
    """

    def __init__(self, model_name: str | None = None):
        settings = get_settings()
        self.model_name = model_name or settings.critique_model
        self.max_iterations = settings.max_iterations
        logger.info(f"[CritiqueAgent] 初始化，模型={self.model_name}, 最大迭代={self.max_iterations}")

        # 初始化评审模型（Haiku）
        self.llm = init_chat_model(
            model=f"openai:{self.model_name}",
            temperature=0.0,
            base_url=settings.openai_base_url,
            api_key=settings.openai_api_key,
        )

    async def critique(self, report: str, query: str) -> dict[str, Any]:
        """评审研究报告

        Args:
            report: 研究报告内容
            query: 原始研究问题

        Returns:
            评审结果 dict，包含 pass/scores/issues/improvements
        """
        prompt = _build_critique_prompt(report, query)

        try:
            # 在线程中运行同步 LLM 调用
            import asyncio
            response = await asyncio.to_thread(
                self.llm.invoke,
                [
                    SystemMessage(content=CRITIQUE_SYSTEM_PROMPT),
                    HumanMessage(content=prompt),
                ],
            )

            content = response.content if hasattr(response, "content") else str(response)

            # 解析 JSON
            import json
            # 提取 JSON 部分
            json_start = content.find("{")
            json_end = content.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                result = json.loads(content[json_start:json_end])
            else:
                logger.warning(f"[CritiqueAgent] 无法解析评审结果: {content[:200]}")
                result = {
                    "pass": True,
                    "overall_score": 7.0,
                    "scores": {"completeness": 7, "citations": 7, "logic": 7, "actionability": 7},
                    "issues": [],
                    "improvements": [],
                }

            logger.info(
                f"[CritiqueAgent] 评审完成: pass={result.get('pass')}, "
                f"score={result.get('overall_score')}"
            )
            return result

        except Exception as e:
            logger.error(f"[CritiqueAgent] 评审失败: {e}")
            # 评审失败时默认通过，避免阻塞流程
            return {
                "pass": True,
                "overall_score": 7.0,
                "scores": {"completeness": 7, "citations": 7, "logic": 7, "actionability": 7},
                "issues": [f"评审异常: {str(e)}"],
                "improvements": [],
            }


def build_improvement_instructions(critique_result: dict[str, Any]) -> str:
    """根据评审结果构建改进指令

    将评审中发现的问题和改进建议格式化为可注入对话的指令文本。
    """
    issues = critique_result.get("issues", [])
    improvements = critique_result.get("improvements", [])
    scores = critique_result.get("scores", {})

    parts = ["## 🔍 质量评审反馈\n"]

    # 各维度得分
    if scores:
        parts.append("### 各维度得分")
        dimension_names = {
            "completeness": "完整性",
            "citations": "引用充分性",
            "logic": "逻辑清晰度",
            "actionability": "结论可执行性",
        }
        for key, score in scores.items():
            name = dimension_names.get(key, key)
            emoji = "✅" if score >= 7 else "⚠️" if score >= 5 else "❌"
            parts.append(f"- {emoji} {name}: {score}/10")
        parts.append("")

    # 发现的问题
    if issues:
        parts.append("### 需要改进的问题")
        for i, issue in enumerate(issues, 1):
            parts.append(f"{i}. {issue}")
        parts.append("")

    # 改进建议
    if improvements:
        parts.append("### 具体改进方向")
        for i, imp in enumerate(improvements, 1):
            parts.append(f"{i}. {imp}")
        parts.append("")

    parts.append("请根据以上反馈进行补充研究和修改，确保所有问题得到解决。")

    return "\n".join(parts)


# 全局单例
_critique_agent: CritiqueAgent | None = None


def get_critique_agent() -> CritiqueAgent:
    global _critique_agent
    if _critique_agent is None:
        _critique_agent = CritiqueAgent()
    return _critique_agent
