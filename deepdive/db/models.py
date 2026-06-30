"""Database models for DeepDive."""

import os
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Boolean, Column, DateTime, Float, Integer, String, Text, JSON,
    select, delete, func, text,
)
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from agent.registry import DEFAULT_AGENTS, DEFAULT_TEMPLATES
from config import get_settings


class Base(DeclarativeBase):
    pass


# ─── 研究任务表 ───


class ResearchRecord(Base):
    """研究任务记录"""

    __tablename__ = "research"

    id = Column(String(16), primary_key=True)
    query = Column(Text, nullable=False)
    template_id = Column(String(32), nullable=True)       # 使用的模板
    status = Column(String(20), nullable=False, default="pending")
    report = Column(Text, nullable=True)
    sources = Column(JSON, nullable=True)                  # 引用来源列表
    quality_score = Column(Integer, nullable=True)
    model = Column(String(50), nullable=False)
    depth = Column(String(20), nullable=False, default="standard")
    research_type = Column(String(20), nullable=False, default="general")

    # 缓存指标
    cache_hit_rate = Column(Float, nullable=True)
    api_calls_saved = Column(Integer, nullable=True)

    # LangSmith
    trace_id = Column(String(64), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    duration_seconds = Column(Float, nullable=True)


# ─── Agent 配置表 ───
class AgentConfig(Base):
    """Agent 配置"""

    __tablename__ = "agents"

    id = Column(String(32), primary_key=True)             # web-researcher
    name = Column(String(100), nullable=False)             # 网页研究员
    description = Column(Text, nullable=False)             # 搜索通用网页信息...
    system_prompt = Column(Text, nullable=False)           # 你是一个研究助手...
    tools = Column(JSON, nullable=False, default=list)     # ["tavily_search", "think_tool"]
    keywords = Column(JSON, nullable=False, default=list)  # ["最新", "趋势", ...] 用于动态路由
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# ─── 研究模板表 ───
class ResearchTemplate(Base):
    """研究模板"""

    __tablename__ = "templates"

    id = Column(String(32), primary_key=True)              # paper-research
    name = Column(String(100), nullable=False)             # 论文研究
    description = Column(Text, nullable=True)              # 专注于学术论文...
    agents = Column(JSON, nullable=False, default=list)    # ["academic-researcher", "citation-checker"]
    system_prompt = Column(Text, nullable=True)            # 主 Agent 提示词（可选，覆盖默认）
    workflow = Column(JSON, nullable=False, default=dict)  # {"max_iterations": 3, "need_critique": true}
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# ─── 数据库操作封装 ───


class Database:
    """异步数据库封装"""

    def __init__(self):
        settings = get_settings()
        db_url = settings.database_url

        self.engine = create_async_engine(db_url, echo=False)
        self.session_factory = async_sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )

    async def init(self):
        """创建所有表"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            # Migrate: add keywords column if missing
            try:
                await conn.execute(text(
                    "ALTER TABLE agents ADD COLUMN keywords JSON DEFAULT '[]'"
                ))
            except Exception:
                pass  # Column already exists
        await self.seed_defaults()

    async def seed_defaults(self):
        """Insert built-in agents and templates if they are missing."""
        async with self.session_factory() as session:
            for agent in DEFAULT_AGENTS.values():
                existing = await session.get(AgentConfig, agent.id)
                if existing:
                    # Sync keywords from code defaults
                    if not existing.keywords:
                        existing.keywords = list(agent.keywords)
                    continue
                session.add(AgentConfig(
                    id=agent.id,
                    name=agent.name,
                    description=agent.description,
                    system_prompt=agent.system_prompt,
                    tools=agent.tools,
                    keywords=list(agent.keywords),
                    is_active=True,
                ))

            for template in DEFAULT_TEMPLATES:
                existing = await session.get(ResearchTemplate, template["id"])
                if existing:
                    continue
                session.add(ResearchTemplate(
                    id=template["id"],
                    name=template["name"],
                    description=template["description"],
                    agents=template["agents"],
                    system_prompt=template.get("system_prompt"),
                    workflow=template["workflow"],
                    is_active=True,
                ))

            await session.commit()

    # ─── Research ───

    async def save_research(self, record: ResearchRecord):
        async with self.session_factory() as session:
            session.add(record)
            await session.commit()

    async def get_research(self, task_id: str) -> Optional[ResearchRecord]:
        async with self.session_factory() as session:
            return await session.get(ResearchRecord, task_id)

    async def update_research(self, task_id: str, data: dict):
        async with self.session_factory() as session:
            record = await session.get(ResearchRecord, task_id)
            if record:
                for key, value in data.items():
                    if hasattr(record, key):
                        setattr(record, key, value)
                await session.commit()

    async def list_research(self, limit: int = 20, offset: int = 0) -> list[ResearchRecord]:
        async with self.session_factory() as session:
            stmt = (
                select(ResearchRecord)
                .order_by(ResearchRecord.created_at.desc())
                .limit(limit)
                .offset(offset)
            )
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def delete_research(self, task_id: str) -> bool:
        async with self.session_factory() as session:
            record = await session.get(ResearchRecord, task_id)
            if record:
                await session.delete(record)
                await session.commit()
                return True
            return False

    # ─── Agents ───

    async def save_agent(self, config: AgentConfig):
        async with self.session_factory() as session:
            session.add(config)
            await session.commit()

    async def get_agent(self, agent_id: str) -> Optional[AgentConfig]:
        async with self.session_factory() as session:
            return await session.get(AgentConfig, agent_id)

    async def list_agents(self, active_only: bool = True) -> list[AgentConfig]:
        async with self.session_factory() as session:
            stmt = select(AgentConfig)
            if active_only:
                stmt = stmt.where(AgentConfig.is_active == True)
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def update_agent(self, agent_id: str, data: dict):
        async with self.session_factory() as session:
            record = await session.get(AgentConfig, agent_id)
            if record:
                for key, value in data.items():
                    if hasattr(record, key):
                        setattr(record, key, value)
                await session.commit()

    async def delete_agent(self, agent_id: str) -> bool:
        async with self.session_factory() as session:
            record = await session.get(AgentConfig, agent_id)
            if record:
                await session.delete(record)
                await session.commit()
                return True
            return False

    # ─── Templates ───

    async def save_template(self, template: ResearchTemplate):
        async with self.session_factory() as session:
            session.add(template)
            await session.commit()

    async def get_template(self, template_id: str) -> Optional[ResearchTemplate]:
        async with self.session_factory() as session:
            return await session.get(ResearchTemplate, template_id)

    async def list_templates(self, active_only: bool = True) -> list[ResearchTemplate]:
        async with self.session_factory() as session:
            stmt = select(ResearchTemplate)
            if active_only:
                stmt = stmt.where(ResearchTemplate.is_active == True)
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def update_template(self, template_id: str, data: dict):
        async with self.session_factory() as session:
            record = await session.get(ResearchTemplate, template_id)
            if record:
                for key, value in data.items():
                    if hasattr(record, key):
                        setattr(record, key, value)
                await session.commit()

    async def delete_template(self, template_id: str) -> bool:
        async with self.session_factory() as session:
            record = await session.get(ResearchTemplate, template_id)
            if record:
                await session.delete(record)
                await session.commit()
                return True
            return False
