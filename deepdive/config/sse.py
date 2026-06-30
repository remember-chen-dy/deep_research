"""Server-Sent Events utilities for streaming research progress."""

import asyncio
from datetime import datetime, timezone
from typing import Any, AsyncGenerator, Optional

from api.schemas import SSEDoneEvent, SSEErrorEvent, SSEProgressEvent, ResearchStatus


class SSEManager:
    """Manages SSE event streaming for a research task."""

    def __init__(self, task_id: str):
        self.task_id = task_id
        self._queue: asyncio.Queue = asyncio.Queue()

    async def send_progress(
        self,
        stage: str,
        message: str,
        agent: Optional[str] = None,
        agent_name: Optional[str] = None,
        progress: Optional[int] = None,
    ):
        """Send a progress event."""
        event = SSEProgressEvent(
            stage=stage,
            message=message,
            agent=agent,
            agent_name=agent_name,
            progress=progress,
        )
        await self._queue.put(("progress", event.model_dump_json()))

    async def send_cancelled(self, task_id: str):
        """Send a cancellation event and close the stream."""
        event = SSEDoneEvent(
            id=task_id,
            status=ResearchStatus.CANCELLED,
        )
        await self._queue.put(("done", event.model_dump_json()))

    async def send_done(
        self,
        task_id: str,
        status: ResearchStatus = ResearchStatus.COMPLETED,
        quality_score: Optional[int] = None,
    ):
        """Send a completion event."""
        event = SSEDoneEvent(
            id=task_id,
            status=status,
            quality_score=quality_score,
        )
        await self._queue.put(("done", event.model_dump_json()))

    async def send_error(self, error: str, detail: Optional[str] = None):
        """Send an error event."""
        event = SSEErrorEvent(error=error, detail=detail)
        await self._queue.put(("error", event.model_dump_json()))

    async def stream(self) -> AsyncGenerator[dict[str, Any], None]:
        """Yield SSE formatted events from the queue."""
        while True:
            try:
                event_type, data = await asyncio.wait_for(
                    self._queue.get(), timeout=1.0
                )
                yield {
                    "event": event_type,
                    "data": data,
                }
                if event_type in ("done", "error"):
                    break
            except asyncio.TimeoutError:
                # Send keepalive comment
                yield {
                    "comment": f"keepalive {datetime.now(timezone.utc).isoformat()}",
                }


# Global registry of active SSE managers
_active_streams: dict[str, SSEManager] = {}


def get_sse_manager(task_id: str) -> SSEManager:
    """Get or create an SSE manager for a task."""
    if task_id not in _active_streams:
        _active_streams[task_id] = SSEManager(task_id)
    return _active_streams[task_id]


def find_sse_manager(task_id: str) -> SSEManager | None:
    """Get an existing SSE manager without creating a new stream."""
    return _active_streams.get(task_id)


def remove_sse_manager(task_id: str):
    """Remove an SSE manager when done."""
    _active_streams.pop(task_id, None)
