from fastapi import Depends, Request, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import get_settings
from app.core.database import get_db

settings = get_settings()

async def get_current_actor(request: Request, db: AsyncSession = Depends(get_db)) -> str:
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
        try:
            from app.services.auth_service import AuthService
            payload = AuthService.decode_token(token)
            return f"user:{payload.get('email', 'unknown')}"
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    if settings.DEBUG:
        return request.headers.get("X-Actor", "admin")
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")

async def require_admin(actor: str = Depends(get_current_actor)) -> str:
    return actor
