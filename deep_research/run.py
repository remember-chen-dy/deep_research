"""Test script for the deep research agent - full workflow."""

from agent import agent
from utils import format_messages
import asyncio
from agents import Agent, Runner, set_trace_processors
from langsmith.integrations.openai_agents_sdk import OpenAIAgentsTracingProcessor


result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "帮我写一个小红书文案，我做了一个ai agent的工具,就是可以结合你的兴趣爱好，成绩，专业选择、还有地区给你推荐适合你的专业，会生成3000字的完整报告，然后链接是👉 http://www.trustguide.top/  目前是免费使用的  字数不要太多 500-600字左右",
            }
        ],
    },
)
format_messages(result["messages"])


if __name__ == "__main__":
    set_trace_processors([OpenAIAgentsTracingProcessor()])
    asyncio.run(agent.invoke(result))
