"""SQLite database models for research persistence."""

import os
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Column, DateTime, Float, Integer, String, Text, select, delete
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from config import get_settings


class Base(DeclarativeBase):
    pass


class ResearchRecord(Base):
    """A persisted research task."""

    __tablename__ = "research"

    id = Column(String(16), primary_key=True)
    query = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    report = Column(Text, nullable=True)
    quality_score = Column(Integer, nullable=True)
    model = Column(String(50), nullable=False)
    depth = Column(String(20), nullable=False, default="standard")
    created_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)


class Database:
    """Async SQLite database wrapper."""

    def __init__(self):
        settings = get_settings()
        # Ensure data directory exists
        db_path = settings.database_url.replace("sqlite+aiosqlite:///", "")
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)

        self.engine = create_async_engine(settings.database_url, echo=False)
        self.session_factory = async_sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )

    async def init(self):
        """Create all tables."""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def save(self, record: ResearchRecord):
        """Insert a new record."""
        async with self.session_factory() as session:
            session.add(record)
            await session.commit()

    async def get(self, task_id: str) -> Optional[ResearchRecord]:
        """Get a record by ID."""
        async with self.session_factory() as session:
            result = await session.get(ResearchRecord, task_id)
            return result

    async def update(self, task_id: str, data: dict):
        """Update a record with partial data."""
        async with self.session_factory() as session:
            record = await session.get(ResearchRecord, task_id)
            if record:
                for key, value in data.items():
                    if hasattr(record, key):
                        setattr(record, key, value)
                await session.commit()

    async def list_all(
        self, limit: int = 20, offset: int = 0
    ) -> list[ResearchRecord]:
        """List records ordered by creation time."""
        async with self.session_factory() as session:
            stmt = (
                select(ResearchRecord)
                .order_by(ResearchRecord.created_at.desc())
                .limit(limit)
                .offset(offset)
            )
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def delete(self, task_id: str) -> bool:
        """Delete a record by ID. Returns True if deleted."""
        async with self.session_factory() as session:
            record = await session.get(ResearchRecord, task_id)
            if record:
                await session.delete(record)
                await session.commit()
                return True
            return False
