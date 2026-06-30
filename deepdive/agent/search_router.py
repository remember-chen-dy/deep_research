"""多源检索路由器 + 向量数据库语义缓存

RAG 流程：
1. 文档加载与切分 — RecursiveCharacterTextSplitter
2. 向量化与存储 — DashScopeEmbeddings (text-embedding-v4) + pgvector
3. 语义检索 — 新查询从向量数据库检索相似结果
"""

import hashlib
from typing import Any

from config import get_settings
from logger import logger


# ─── 文档切分器（LangChain 多策略切分）─────────────────

class DocumentChunker:
    """将长文本切分为可检索的 chunk

    策略：
    1. Markdown 报告：先按 ##/### 标题切分，再对大段落做字符级 sub-chunk
    2. 普通搜索结果：RecursiveCharacterTextSplitter 字符级切分
    """

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 100):
        from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

        self._header_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=[
                ("##", "section"),
                ("###", "subsection"),
            ],
            strip_headers=True,
        )
        self._chunk_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?", " "],
        )

    def load_markdown_file(self, file_path: str) -> str:
        """使用 LangChain Markdown 加载器读取报告文件"""
        from langchain_community.document_loaders import UnstructuredMarkdownLoader
        loader = UnstructuredMarkdownLoader(file_path, mode="single")
        docs = loader.load()
        return docs[0].page_content if docs else ""

    def split_text(self, text: str) -> list[str]:
        return self._chunk_splitter.split_text(text)

    def _build_chunk_text(self, content: str, metadata: dict) -> str:
        parts = []
        section = metadata.get("section")
        subsection = metadata.get("subsection")
        if section:
            parts.append(f"## {section}")
        if subsection:
            parts.append(f"### {subsection}")
        parts.append(content)
        return "\n\n".join(parts)

    def split_search_results(self, results: str) -> list[dict[str, str]]:
        chunks = self.split_markdown(results) if results.strip().startswith("#") else self.split_plain_text(results)
        return [
            {
                "text": chunk,
                "source": "search_result",
                "hash": hashlib.md5(chunk.encode()).hexdigest(),
            }
            for chunk in chunks
        ]

    def split_markdown(self, text: str) -> list[str]:
        all_chunks: list[str] = []
        header_docs = self._header_splitter.split_text(text)

        for doc in header_docs:
            content = doc.page_content.strip()
            if not content or len(content) < 20:
                continue

            if len(content) <= self._chunk_splitter._chunk_size:
                full_text = self._build_chunk_text(content, doc.metadata)
                all_chunks.append(full_text)
            else:
                sub_chunks = self._chunk_splitter.split_text(content)
                for sc in sub_chunks:
                    full_text = self._build_chunk_text(sc, doc.metadata)
                    all_chunks.append(full_text)

        if not all_chunks:
            all_chunks = self.split_plain_text(text)

        return all_chunks

    def split_plain_text(self, text: str) -> list[str]:
        return self._chunk_splitter.split_text(text)
        
# ─── Embedding 服务（DashScopeEmbeddings）────────────────

class EmbeddingService:
    """文本向量化服务

    使用阿里云 DashScope 的 text-embedding-v4 模型，1024 维。
    通过 LangChain 的 DashScopeEmbeddings 封装调用。
    """

    def __init__(self):
        from langchain_community.embeddings import DashScopeEmbeddings
        self._api_key = "sk-59c734d97ba447dc9983c2987c32c83d"
        self._model = "text-embedding-v4"
        self._embeddings = DashScopeEmbeddings(
            model=self._model,
            dashscope_api_key=self._api_key,
        )

    def embed_query(self, text: str) -> list[float]:
        """同步生成单条文本的 embedding"""
        return self._embeddings.embed_query(text)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """同步批量生成 embedding"""
        return self._embeddings.embed_documents(texts)

    async def embed(self, text: str) -> list[float]:
        """异步生成单条文本的 embedding"""
        import asyncio
        return await asyncio.to_thread(self.embed_query, text)

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """异步批量生成 embedding"""
        import asyncio
        return await asyncio.to_thread(self.embed_documents, texts)


# ─── pgvector 向量数据库 ──────────────────────────────

class VectorStore:
    """基于 pgvector 的向量数据库 + BM25 混合检索

    使用 PostgreSQL + pgvector 扩展存储向量，结合 BM25 关键词检索，
    通过 RRF (Reciprocal Rank Fusion) 融合两种检索结果。
    """

    def __init__(self):
        self._engine = None
        self._embedding = EmbeddingService()
        self._initialized = False
        self._bm25_retriever = None
        self._bm25_docs: list = []

    async def _get_engine(self):
        if self._engine is None:
            from sqlalchemy.ext.asyncio import create_async_engine
            settings = get_settings()
            self._engine = create_async_engine(settings.database_url, echo=False)
        return self._engine

    async def init_table(self):
        """创建向量表（如果不存在）"""
        if self._initialized:
            return
        engine = await self._get_engine()
        from sqlalchemy import text
        async with engine.begin() as conn:
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            await conn.execute(text("""
                CREATE TABLE IF NOT EXISTS search_vectors (
                    id SERIAL PRIMARY KEY,
                    content_hash VARCHAR(32) UNIQUE NOT NULL,
                    chunk_text TEXT NOT NULL,
                    embedding vector(1024) NOT NULL,
                    result_text TEXT,
                    source VARCHAR(32) DEFAULT 'search',
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """))
            await conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_search_vectors_embedding
                ON search_vectors USING ivfflat (embedding vector_cosine_ops)
                WITH (lists = 10)
            """))
        self._initialized = True
        logger.info("[VectorStore] pgvector 表初始化完成")

    async def _load_all_chunks(self) -> list[tuple[str, str, str]]:
        engine = await self._get_engine()
        from sqlalchemy import text as sql_text
        async with engine.begin() as conn:
            result = await conn.execute(sql_text(
                "SELECT chunk_text, result_text, content_hash FROM search_vectors ORDER BY id"
            ))
            return [(row[0], row[1] or "", row[2]) for row in result.fetchall()]

    async def _rebuild_bm25(self):
        from langchain_community.retrievers import BM25Retriever
        from langchain_core.documents import Document

        rows = await self._load_all_chunks()
        if not rows:
            self._bm25_retriever = None
            self._bm25_docs = []
            return

        self._bm25_docs = [
            Document(
                page_content=chunk_text,
                metadata={"result_text": result_text, "content_hash": content_hash},
            )
            for chunk_text, result_text, content_hash in rows
        ]
        self._bm25_retriever = BM25Retriever.from_documents(self._bm25_docs)
        logger.info(f"[VectorStore] BM25 索引已重建, 文档数={len(self._bm25_docs)}")

    async def store(self, query: str, chunks: list[dict], full_result: str):
        """存储搜索结果的 chunk 向量

        流程：chunk 文本 → DashScopeEmbeddings 生成向量 → 存入 pgvector → 重建 BM25 索引
        """
        await self.init_table()
        engine = await self._get_engine()
        from sqlalchemy import text as sql_text

        texts = [chunk["text"] for chunk in chunks]
        embeddings = await self._embedding.embed_batch(texts)

        stored = 0
        async with engine.begin() as conn:
            for chunk, embedding in zip(chunks, embeddings):
                try:
                    await conn.execute(sql_text("""
                        INSERT INTO search_vectors (content_hash, chunk_text, embedding, result_text, source)
                        VALUES (:hash, :chunk, CAST(:embedding AS vector), :result, :source)
                        ON CONFLICT (content_hash) DO NOTHING
                    """), {
                        "hash": chunk["hash"],
                        "chunk": chunk["text"],
                        "embedding": str(embedding),
                        "result": full_result[:5000],
                        "source": chunk.get("source", "search"),
                    })
                    stored += 1
                except Exception as e:
                    logger.warning(f"[VectorStore] 存储 chunk 失败: {e}")

        logger.info(f"[VectorStore] 已存储 {stored}/{len(chunks)} 个 chunk 向量")

        if stored > 0:
            await self._rebuild_bm25()

    async def _vector_search(self, query: str, top_k: int = 10) -> list[dict]:
        engine = await self._get_engine()
        from sqlalchemy import text as sql_text

        query_vec = await self._embedding.embed(query)
        vec_str = str(query_vec).replace(' ', '')

        async with engine.begin() as conn:
            result = await conn.execute(sql_text(f"""
                SELECT chunk_text, result_text, content_hash,
                       1 - (embedding <=> '{vec_str}'::vector) AS similarity
                FROM search_vectors
                ORDER BY embedding <=> '{vec_str}'::vector
                LIMIT :top_k
            """), {"top_k": top_k})

            return [
                {
                    "chunk_text": row[0],
                    "result_text": row[1],
                    "content_hash": row[2],
                    "similarity": float(row[3]),
                }
                for row in result.fetchall()
            ]

    async def _bm25_search(self, query: str, top_k: int = 10) -> list[dict]:
        if self._bm25_retriever is None:
            return []

        docs = self._bm25_retriever.invoke(query)
        return [
            {
                "chunk_text": doc.page_content,
                "result_text": doc.metadata.get("result_text", ""),
                "content_hash": doc.metadata.get("content_hash", ""),
            }
            for doc in docs[:top_k]
        ]

    def _check_relevance(self, query: str, chunks: list[str]) -> bool:
        """关键词门禁：如果查询词跟检索结果没有任何重叠，就是假命中"""
        import re

        stop_words = {
            "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一",
            "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着",
            "没有", "看", "好", "自己", "这", "他", "她", "它", "们", "那", "些",
            "什么", "怎么", "如何", "哪个", "为什么", "可以", "这个", "那个",
            "进行", "使用", "通过", "相关", "需要", "已经", "可能", "主要",
            "the", "a", "an", "is", "are", "of", "in", "to", "for", "with",
            "and", "or", "on", "at", "by", "from", "as", "be", "it", "this",
            "that", "which", "have", "has", "been", "can", "will", "would",
        }

        delim = re.compile(r"[\s,，、。！？；：""''（）()]+")
        keywords = [w for w in delim.split(query.lower()) if len(w) >= 2 and w not in stop_words]
        if not keywords:
            return False

        combined = " ".join(chunks).lower()
        matched = sum(1 for kw in keywords if kw in combined)
        ratio = matched / len(keywords)

        logger.info(f"[VectorStore] 关键词门禁: {matched}/{len(keywords)} 命中 (ratio={ratio:.2f}), keywords={keywords[:10]}")

        return ratio >= 0.20

    def _rrf_fuse(
        self,
        vector_results: list[dict],
        bm25_results: list[dict],
        k: int = 60,
    ) -> list[tuple[str, float]]:
        """RRF 融合：两个检索器都对同一 chunk 打分时分数叠加，要求共识"""
        scores: dict[str, float] = {}

        for rank, item in enumerate(vector_results):
            key = item["chunk_text"]
            scores[key] = scores.get(key, 0.0) + 1.0 / (k + rank + 1)

        for rank, item in enumerate(bm25_results):
            key = item["chunk_text"]
            scores[key] = scores.get(key, 0.0) + 1.0 / (k + rank + 1)

        return sorted(scores.items(), key=lambda x: x[1], reverse=True)

    async def search(self, query: str, top_k: int = 3, threshold: float = 0.80) -> str | None:
        """混合检索：向量硬过滤 → BM25 重排 → RRF 融合 → 返回相关 chunk 片段

        流程：
        1. 向量检索 top-10，仅保留 cosine ≥ 0.5 的候选（语义门槛）
        2. BM25 关键词检索 top-10
        3. RRF 融合两种排序（按 chunk_text 聚合）
        4. 归一化分数 ≥ threshold → 返回 top-k 个相关 chunk 拼接的文本
        """
        await self.init_table()

        try:
            vector_results = await self._vector_search(query, top_k=10)

            vector_relevant = [r for r in vector_results if r["similarity"] >= 0.50]
            if not vector_relevant:
                logger.info("[VectorStore] 向量语义相关性不足，跳过缓存")
                return None

            bm25_results = await self._bm25_search(query, top_k=10)

            fused = self._rrf_fuse(vector_relevant, bm25_results)
            if not fused:
                return None

            best_chunk, best_rrf_score = fused[0]

            rrf_k = 60
            max_possible = 2.0 / (rrf_k + 1)
            normalized_score = best_rrf_score / max_possible if max_possible > 0 else 0

            result_chunks = [chunk for chunk, _ in fused[:top_k]]

            logger.info(
                f"[VectorStore] 混合检索完成: "
                f"向量={len(vector_results)}, BM25={len(bm25_results)}, "
                f"融合后={len(fused)}, RRF最高={best_rrf_score:.5f}(归一化={normalized_score:.4f}), "
                f"阈值={threshold}"
            )

            if normalized_score >= threshold:
                if not self._check_relevance(query, result_chunks):
                    logger.info("[VectorStore] 关键词门禁未通过，放弃缓存（疑似假命中）")
                    return None
                return "\n\n---\n\n".join(result_chunks)

            return None

        except Exception as e:
            logger.warning(f"[VectorStore] 混合检索失败: {e}")
            return None

    async def stats(self) -> dict:
        await self.init_table()
        engine = await self._get_engine()
        from sqlalchemy import text
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT COUNT(*) FROM search_vectors"))
            count = result.scalar()
        return {"total_chunks": count}

    async def close(self):
        if self._engine:
            await self._engine.dispose()
            self._engine = None


# ─── 搜索源定义 ────────────────────────────────────────

SEARCH_SOURCES = {
    "tavily": {
        "description": "通用网页搜索",
        "keywords": ["什么", "如何", "为什么", "背景", "介绍", "新闻", "最新"],
    },
    "arxiv": {
        "description": "学术论文搜索",
        "keywords": ["论文", "paper", "arxiv", "模型", "算法", "方法", "研究", "综述"],
    },
    "github": {
        "description": "代码仓库搜索",
        "keywords": ["代码", "github", "开源", "框架", "库", "SDK", "repo", "工具"],
    },
    "news": {
        "description": "新闻搜索",
        "keywords": ["新闻", "市场", "行业", "动态", "消息", "融资", "上市"],
    },
    "benchmark": {
        "description": "基准测试搜索",
        "keywords": ["性能", "benchmark", "对比", "评测", "吞吐", "延迟", "速度"],
    },
}


# ─── SearchRouter ──────────────────────────────────────

class SearchRouter:
    """多源检索路由器 + 向量数据库语义缓存"""

    def __init__(self):
        self.vector_store = VectorStore()
        self.chunker = DocumentChunker(chunk_size=500, chunk_overlap=100)

    def _select_sources(self, query: str) -> list[str]:
        query_lower = query.lower()
        scores: dict[str, int] = {}
        for source, config in SEARCH_SOURCES.items():
            score = sum(1 for kw in config["keywords"] if kw in query_lower)
            if score > 0:
                scores[source] = score
        if not scores:
            return ["tavily"]
        return sorted(scores, key=scores.get, reverse=True)[:2]

    async def search(
        self,
        query: str,
        search_func: Any,
        max_results: int = 3,
    ) -> str:
        """执行带向量缓存的多源搜索"""
        # 1. 从向量数据库检索
        cached = await self.vector_store.search(query, top_k=3)
        if cached:
            logger.info("[SearchRouter] 向量缓存命中！使用历史结果")
            return cached
        
        # 2. 选择搜索源
        sources = self._select_sources(query)
        logger.info(f"[SearchRouter] 查询='{query[:50]}...' → 选择源: {sources}")

        # 3. 执行搜索
        all_results = []
        for source in sources:
            try:
                if source == "tavily":
                    result = search_func(query, max_results=max_results, topic="general")
                elif source == "news":
                    result = search_func(query, max_results=max_results, topic="news")
                elif source == "arxiv":
                    result = search_func(f"arxiv OR preprint {query}", max_results=max_results)
                elif source == "github":
                    result = search_func(f"site:github.com {query}", max_results=max_results)
                elif source == "benchmark":
                    result = search_func(f"benchmark performance {query}", max_results=max_results)
                else:
                    result = search_func(query, max_results=max_results)
                all_results.append(f"[来源: {source}]\n{result}")
            except Exception as e:
                logger.warning(f"[SearchRouter] 搜索源 {source} 失败: {e}")

        merged = "\n\n---\n\n".join(all_results) if all_results else "未找到相关结果。"

        # 4. 文档切分 → DashScopeEmbeddings 向量化 → 存入 pgvector
        try:
            chunks = self.chunker.split_search_results(merged)
            await self.vector_store.store(query, chunks, merged)
            logger.info(f"[SearchRouter] 已将 {len(chunks)} 个 chunk 存入向量数据库")
        except Exception as e:
            logger.warning(f"[SearchRouter] 向量存储失败: {e}")

        return merged

    async def close(self):
        await self.vector_store.close()


# ─── 全局单例 ──────────────────────────────────────────

_search_router: SearchRouter | None = None


def get_search_router() -> SearchRouter:
    global _search_router
    if _search_router is None:
        _search_router = SearchRouter()
    return _search_router
