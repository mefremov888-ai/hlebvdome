"""Base AgentExecutor — common safety pipeline for all AI agents.

Each agent inherits from this base; concrete agents override `_run`. The
executor records an AgentAction row (pending → running → completed/failed)
so admins can audit and replay any AI-driven change.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import AgentAction, AgentRole

logger = logging.getLogger("uvinskie.agents")


class AgentExecutor:
    role: AgentRole = AgentRole.CONTENT

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def execute(
        self,
        *,
        task: str,
        target_type: str,
        target_id: Optional[UUID] = None,
        context: Optional[dict[str, Any]] = None,
        actor: str = "system",
    ) -> AgentAction:
        action = AgentAction(
            agent_role=self.role,
            target_type=target_type,
            target_id=target_id,
            task=task,
            status="running",
            context=context or {},
        )
        self.db.add(action)
        await self.db.flush()

        try:
            result = await self._run(task=task, target_type=target_type, target_id=target_id, context=context or {})
            action.result = result
            action.status = "completed"
            action.approved_by = actor
            action.approved_at = datetime.now(timezone.utc)
        except Exception as e:
            logger.exception("agent failed: %s", e)
            action.status = "failed"
            action.error = f"{e.__class__.__name__}: {e}"
        await self.db.flush()
        return action

    async def _run(
        self,
        *,
        task: str,
        target_type: str,
        target_id: Optional[UUID],
        context: dict[str, Any],
    ) -> dict[str, Any]:
        raise NotImplementedError
