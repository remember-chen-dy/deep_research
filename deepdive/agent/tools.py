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


def _run_tavily_search(query: str, max_results: int = 1, topic: str = "general") -> str:
    logger.info(f"Tavily search: query={query}, max_results={max_results}, topic={topic}")
    try:
        search_results = tavily_client.search(
            query, max_results=max_results, topic=topic, timeout=30
        )
    except Exception as e:
        logger.error(f"Tavily API 调用失败: {e}")
        return f"搜索失败: Tavily API 请求超时或出错 - {e}"

    results = search_results.get("results", [])
    logger.info(f"Tavily search returned {len(results)} results")

    if not results:
        return f"未找到与 '{query}' 相关的结果。"

    result_texts = []
    for result in results:
        url = result["url"]
        title = result.get("title", "Untitled")
        content = fetch_webpage_content(url, timeout=10.0)
        result_texts.append(
            f"## {title}\n**URL:** {url}\n\n{content}\n\n---\n"
        )

    return f"🔍 Found {len(result_texts)} result(s) for '{query}':\n\n{''.join(result_texts)}"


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
    return _run_tavily_search(query=query, max_results=max_results, topic=topic)


@tool(parse_docstring=True)
def arxiv_search(
    query: str,
    max_results: Annotated[int, InjectedToolArg] = 1,
) -> str:
    """Search academic papers and preprints.

    Args:
        query: Academic search query
        max_results: Max results to return

    Returns:
        Academic search results with source content
    """
    return _run_tavily_search(f"arxiv OR preprint OR paper {query}", max_results=max_results)


@tool(parse_docstring=True)
def scholar_search(
    query: str,
    max_results: Annotated[int, InjectedToolArg] = 1,
) -> str:
    """Search scholarly articles, surveys, and citations.

    Args:
        query: Scholarly search query
        max_results: Max results to return

    Returns:
        Scholarly search results with source content
    """
    return _run_tavily_search(f"scholar survey citation {query}", max_results=max_results)


@tool(parse_docstring=True)
def github_search(
    query: str,
    max_results: Annotated[int, InjectedToolArg] = 1,
) -> str:
    """Search GitHub repositories and technical discussions.

    Args:
        query: GitHub search query
        max_results: Max results to return

    Returns:
        GitHub-oriented search results with source content
    """
    return _run_tavily_search(f"site:github.com {query}", max_results=max_results)


@tool(parse_docstring=True)
def news_search(
    query: str,
    max_results: Annotated[int, InjectedToolArg] = 1,
) -> str:
    """Search recent news and market updates.

    Args:
        query: News search query
        max_results: Max results to return

    Returns:
        News search results with source content
    """
    return _run_tavily_search(query=query, max_results=max_results, topic="news")


@tool(parse_docstring=True)
def benchmark_search(
    query: str,
    max_results: Annotated[int, InjectedToolArg] = 1,
) -> str:
    """Search benchmarks, performance comparisons, and adoption data.

    Args:
        query: Benchmark search query
        max_results: Max results to return

    Returns:
        Benchmark search results with source content
    """
    return _run_tavily_search(f"benchmark performance comparison {query}", max_results=max_results)


@tool(parse_docstring=True)
def think_tool(reflection: str) -> str:
    """Strategic reflection on research progress and next steps.

    Args:
        reflection: Detailed reflection on findings, gaps, and plan

    Returns:
        Confirmation that reflection was recorded
    """
    return f"Reflection recorded: {reflection}"


@tool(parse_docstring=True)
def data_analysis(notes: str) -> str:
    """Record structured analysis of findings, numbers, and patterns.

    Args:
        notes: Analysis notes, comparisons, or extracted metrics

    Returns:
        Confirmation that the analysis was recorded
    """
    return f"Analysis recorded: {notes}"
