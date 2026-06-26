"""Research tools — Tavily search + think tool."""

import os

import httpx
from dotenv import load_dotenv
from langchain_core.tools import InjectedToolArg, tool
from markdownify import markdownify
from tavily import TavilyClient
from typing_extensions import Annotated, Literal

from logger import logger

load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def fetch_webpage_content(url: str, timeout: float = 15.0) -> str:
    """Fetch and convert webpage content to markdown."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    try:
        response = httpx.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        return markdownify(response.text)
    except Exception as e:
        return f"Error fetching {url}: {e}"


@tool(parse_docstring=True)
def tavily_search(
    query: str,
    max_results: Annotated[int, InjectedToolArg] = 1,
    topic: Annotated[
        Literal["general", "news", "finance"], InjectedToolArg
    ] = "general",
) -> str:
    """Search the web using Tavily and return full webpage content.

    Args:
        query: Search query
        max_results: Max results to return
        topic: Topic filter — general, news, or finance

    Returns:
        Search results with full webpage content as markdown
    """
    logger.info(f"Tavily search: query={query}, max_results={max_results}, topic={topic}")
    search_results = tavily_client.search(
        query, max_results=max_results, topic=topic
    )
    logger.info(f"Tavily search returned {len(search_results.get('results', []))} results")

    result_texts = []
    for result in search_results.get("results", []):
        url = result["url"]
        title = result["title"]
        content = fetch_webpage_content(url)
        result_texts.append(
            f"## {title}\n**URL:** {url}\n\n{content}\n\n---\n"
        )

    return f"🔍 Found {len(result_texts)} result(s) for '{query}':\n\n{''.join(result_texts)}"


@tool(parse_docstring=True)
def think_tool(reflection: str) -> str:
    """Strategic reflection on research progress and next steps.

    Args:
        reflection: Detailed reflection on findings, gaps, and plan

    Returns:
        Confirmation that reflection was recorded
    """
    return f"Reflection recorded: {reflection}"
