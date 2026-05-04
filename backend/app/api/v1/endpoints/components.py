"""components API — stub. Run 'claude' to implement from CLAUDE.md spec."""
from fastapi import APIRouter
router = APIRouter()

@router.get("/stub")
async def stub():
    return {"module": "components", "status": "stub — implement via Claude Code"}
