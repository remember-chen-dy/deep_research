"""Research API routes."""

import threading
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, HTTPException
from sse_starlette.sse import EventSourceResponse

from api.schemas import (
    ExportRequest,
    ResearchListItem,
    ResearchRequest,
    ResearchResponse,
    ResearchDepth,
    ResearchStatus,
)
from config.sse import find_sse_manager, get_sse_manager, remove_sse_manager
from db.models import Database, ResearchRecord
from logger import logger
from agent.core import run_research

router = APIRouter(prefix="/api/research", tags=["research"])

# In-memory task registry (replace with DB in production)
_tasks: dict[str, ResearchResponse] = {}
_cancel_events: dict[str, threading.Event] = {}


TERMINAL_STATUSES = {
    ResearchStatus.COMPLETED,
    ResearchStatus.FAILED,
    ResearchStatus.CANCELLED,
}


@router.post("/chatmodel", response_model=ResearchResponse, status_code=202)
async def create_research(
    request: ResearchRequest,
    background_tasks: BackgroundTasks,
):
    """Submit a new research task. Returns immediately with task_id."""
    task_id = str(uuid.uuid4())[:8]
    now = datetime.now(timezone.utc)
    logger.info(f"New research task: id={task_id}, type={request.research_type.value}, query={request.query[:50]}...")

    task = ResearchResponse(
        id=task_id,
        query=request.query,
        status=ResearchStatus.PENDING,
        model=request.model or "default",
        # depth=request.depth,
        created_at=now,
    )
    _tasks[task_id] = task
    cancel_event = threading.Event()
    _cancel_events[task_id] = cancel_event

    # # Save to DB
    db = Database()
    await db.save_research(ResearchRecord(
        id=task_id,
        query=request.query,
        status=ResearchStatus.PENDING.value,
        model=request.model or "default",
        # depth=request.depth.value,
        research_type=request.research_type.value,
        created_at=now,
    ))

    # Run research in background
    background_tasks.add_task(
        _run_research, task_id, request.query, request.model, request.research_type.value, cancel_event
    )

    return task


@router.get("/{task_id}/stream")
async def stream_research(task_id: str):
    """Stream research progress via SSE."""

    async def event_generator():
        sse = get_sse_manager(task_id)
        async for event in sse.stream():
            yield event
        remove_sse_manager(task_id)

    return EventSourceResponse(event_generator())


@router.post("/{task_id}/cancel", response_model=ResearchResponse)
async def cancel_research(task_id: str):
    """Cancel an active research task."""
    task = _tasks.get(task_id)
    if task and task.status in TERMINAL_STATUSES:
        return task

    cancel_event = _cancel_events.get(task_id)
    if not task and not cancel_event:
        db = Database()
        record = await db.get_research(task_id)
        if not record:
            raise HTTPException(status_code=404, detail="Research not found")
        if record.status not in {s.value for s in TERMINAL_STATUSES}:
            await db.update_research(task_id, {
                "status": ResearchStatus.CANCELLED.value,
                "completed_at": datetime.now(timezone.utc),
            })
            record = await db.get_research(task_id)
        return ResearchResponse(
            id=record.id,
            query=record.query,
            status=ResearchStatus(record.status),
            report=record.report,
            sources=[],
            quality_score=record.quality_score,
            model=record.model,
            depth=ResearchDepth(record.depth),
            created_at=record.created_at,
            completed_at=record.completed_at,
            duration_seconds=record.duration_seconds,
        )

    if cancel_event:
        cancel_event.set()

    now = datetime.now(timezone.utc)
    if task:
        task.status = ResearchStatus.CANCELLED
        task.completed_at = now

    db = Database()
    await db.update_research(task_id, {
        "status": ResearchStatus.CANCELLED.value,
        "completed_at": now,
    })

    sse = find_sse_manager(task_id)
    if sse:
        await sse.send_progress("cancelled", "研究已停止")
        await sse.send_cancelled(task_id)

    return task or await get_research(task_id)


@router.get("/{task_id}", response_model=ResearchResponse)
async def get_research(task_id: str):
    """Get research result by ID."""
    # Check memory first
    if task_id in _tasks:
        return _tasks[task_id]

    # Check DB
    db = Database()
    record = await db.get_research(task_id)
    if not record:
        raise HTTPException(status_code=404, detail="Research not found")

    return ResearchResponse(
        id=record.id,
        query=record.query,
        status=ResearchStatus(record.status),
        report=record.report,
        sources=[],  # TODO: parse from record
        quality_score=record.quality_score,
        model=record.model,
        depth=ResearchDepth(record.depth),
        created_at=record.created_at,
        completed_at=record.completed_at,
        duration_seconds=record.duration_seconds,
    )


@router.get("", response_model=list[ResearchListItem])
async def list_research(limit: int = 20, offset: int = 0):
    """List research history."""
    db = Database()
    records = await db.list_research(limit=limit, offset=offset)
    return [
        ResearchListItem(
            id=r.id,
            query=r.query,
            status=ResearchStatus(r.status),
            quality_score=r.quality_score,
            model=r.model,
            created_at=r.created_at,
            duration_seconds=r.duration_seconds,
        )
        for r in records
    ]


@router.delete("/{task_id}", status_code=204)
async def delete_research(task_id: str):
    """Delete a research record."""
    db = Database()
    deleted = await db.delete_research(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Research not found")
    _tasks.pop(task_id, None)


@router.post("/{task_id}/export")
async def export_research(task_id: str, request: ExportRequest):
    """Export research report in specified format."""
    # Placeholder — implement PDF/HTML export
    if task_id not in _tasks:
        db = Database()
        record = await db.get_research(task_id)
        if not record:
            raise HTTPException(status_code=404, detail="Research not found")
        report = record.report or ""
    else:
        report = _tasks[task_id].report or ""

    return {"format": request.format, "content": report}

# ─── Background Task ───
async def _run_research(
    task_id: str,
    query: str,
    model: str | None,
    research_type: str = "general",
    cancel_event: threading.Event | None = None,
):
    """Run the research agent in background and update state via SSE."""
    sse = get_sse_manager(task_id)
    now = datetime.now(timezone.utc)

    try:
        if cancel_event and cancel_event.is_set():
            await _mark_research_cancelled(task_id, now)
            await sse.send_cancelled(task_id)
            return

        _tasks[task_id].status = ResearchStatus.PLANNING
        type_labels = {"general": "通用研究", "paper": "论文研究", "tech_stack": "技术选型", "market": "市场分析"}
        label = type_labels.get(research_type, "通用研究")
        #写入sse计划阶段
        await sse.send_progress("planning", f"正在分析研究需求 [{label}]，制定研究计划...")

        # Stream agent progress
        async for event in run_research(
            query=query,
            model=model,
            research_type=research_type,
            cancel_event=cancel_event,
        ):
            if cancel_event and cancel_event.is_set():
                await _mark_research_cancelled(task_id, now)
                await sse.send_cancelled(task_id)
                return

            if event.get("cancelled"):
                await _mark_research_cancelled(task_id, now)
                await sse.send_progress("cancelled", event.get("message", "研究已停止"))
                await sse.send_cancelled(task_id)
                return

            stage = event.get("stage", "searching")
            message = event.get("message", "")
            agent = event.get("agent")
            await sse.send_progress(stage=stage, message=message, agent=agent)

            # Update in-memory state
            if stage == "searching":
                _tasks[task_id].status = ResearchStatus.SEARCHING
            elif stage == "synthesizing":
                _tasks[task_id].status = ResearchStatus.SYNTHESIZING
            elif stage == "evaluating":
                _tasks[task_id].status = ResearchStatus.EVALUATING

            # If final report
            if event.get("report"):
                if cancel_event and cancel_event.is_set():
                    await _mark_research_cancelled(task_id, now)
                    await sse.send_cancelled(task_id)
                    return
                _tasks[task_id].report = event["report"]
                _tasks[task_id].status = ResearchStatus.COMPLETED
                _tasks[task_id].quality_score = event.get("quality_score")
                completed_at = datetime.now(timezone.utc)
                _tasks[task_id].completed_at = completed_at
                _tasks[task_id].duration_seconds = (completed_at - now).total_seconds()

        # Save to DB
        db = Database()
        await db.update_research(task_id, {
            "status": ResearchStatus.COMPLETED.value,
            "report": _tasks[task_id].report,
            "quality_score": _tasks[task_id].quality_score,
            "completed_at": _tasks[task_id].completed_at,
            "duration_seconds": _tasks[task_id].duration_seconds,
        })

        await sse.send_done(
            task_id=task_id,
            status=ResearchStatus.COMPLETED,
            quality_score=_tasks[task_id].quality_score,
        )

    except Exception as e:
        if cancel_event and cancel_event.is_set():
            await _mark_research_cancelled(task_id, now)
            await sse.send_cancelled(task_id)
            return
        _tasks[task_id].status = ResearchStatus.FAILED
        await sse.send_error(error=str(e), detail=type(e).__name__)

        db = Database()
        await db.update_research(task_id, {"status": ResearchStatus.FAILED.value})
    finally:
        _cancel_events.pop(task_id, None)


async def _mark_research_cancelled(task_id: str, started_at: datetime):
    """Persist a cancelled task state."""
    completed_at = datetime.now(timezone.utc)
    task = _tasks.get(task_id)
    if task:
        task.status = ResearchStatus.CANCELLED
        task.completed_at = completed_at
        task.duration_seconds = (completed_at - started_at).total_seconds()

    db = Database()
    await db.update_research(task_id, {
        "status": ResearchStatus.CANCELLED.value,
        "completed_at": completed_at,
        "duration_seconds": task.duration_seconds if task else None,
    })
