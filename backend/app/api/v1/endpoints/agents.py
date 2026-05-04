"""AI Agents API — run an agent task and inspect history."""
from __future__ import annotations
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.content_agent import ContentAgent
from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.models.models import AgentAction, AgentRole
from app.schemas.agent import AgentActionListOut, AgentActionOut, AgentRunRequest

router = APIRouter()


@router.post("/run", response_model=AgentActionOut, status_code=status.HTTP_201_CREATED)
async def run_agent(
    payload: AgentRunRequest,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    if payload.agent != AgentRole.CONTENT:
        # Only ContentAgent is implemented in this slice
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Agent '{payload.agent}' is not yet implemented",
        )
    agent = ContentAgent(db)
    action = await agent.execute(
        task=payload.task,
        target_type=payload.target_type,
        target_id=payload.target_id,
        context=payload.context,
        actor=actor,
    )
    return AgentActionOut.model_validate(action)


@router.get("", response_model=AgentActionListOut)
async def list_agent_actions(
    role: Optional[AgentRole] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    target_type: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    base = select(AgentAction)
    if role:
        base = base.where(AgentAction.agent_role == role)
    if status_filter:
        base = base.where(AgentAction.status == status_filter)
    if target_type:
        base = base.where(AgentAction.target_type == target_type)
    total = (
        await db.execute(select(func.count()).select_from(base.subquery()))
    ).scalar_one()
    rows = list(
        (
            await db.execute(
                base.order_by(desc(AgentAction.created_at)).limit(limit).offset(offset)
            )
        )
        .scalars()
        .all()
    )
    return AgentActionListOut(
        items=[AgentActionOut.model_validate(r) for r in rows], total=int(total or 0)
    )


@router.get("/{action_id}", response_model=AgentActionOut)
async def get_agent_action(
    action_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    action = (
        await db.execute(select(AgentAction).where(AgentAction.id == action_id))
    ).scalar_one_or_none()
    if not action:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent action not found")
    return AgentActionOut.model_validate(action)
