"""LangGraph streaming callbacks for SSE integration."""

from typing import Any, Optional
from langchain_core.callbacks import AsyncCallbackHandler
from langchain_core.outputs import LLMResult


class StreamingCallbackHandler(AsyncCallbackHandler):
    """Captures LangGraph/LangChain events and forwards them to SSE."""

    def __init__(self, on_event: callable):
        self.on_event = on_event

    async def on_llm_start(
        self, serialized: dict[str, Any], prompts: list[str], **kwargs
    ):
        """Called when LLM starts generating."""
        await self.on_event({
            "stage": "thinking",
            "message": "Agent is thinking...",
        })

    async def on_llm_end(self, response: LLMResult, **kwargs):
        """Called when LLM finishes generating."""
        pass

    async def on_tool_start(
        self, serialized: dict[str, Any], input_str: str, **kwargs
    ):
        """Called when a tool starts executing."""
        tool_name = serialized.get("name", "unknown")
        await self.on_event({
            "stage": "searching",
            "message": f"Using tool: {tool_name}",
        })

    async def on_tool_end(self, output: str, **kwargs):
        """Called when a tool finishes."""
        pass

    async def on_tool_error(self, error: BaseException, **kwargs):
        """Called when a tool errors."""
        await self.on_event({
            "stage": "error",
            "message": f"Tool error: {error}",
        })
