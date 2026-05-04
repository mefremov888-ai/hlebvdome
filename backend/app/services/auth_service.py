"""Auth Service — JWT tokens + bcrypt password hashing."""
from __future__ import annotations
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import get_settings
from app.models.auth_models import AdminUser
settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthService:
    def __init__(self, db: AsyncSession): self.db = db
    @staticmethod
    def hash_password(password: str) -> str: return pwd_context.hash(password)
    @staticmethod
    def verify_password(plain: str, hashed: str) -> bool: return pwd_context.verify(plain, hashed)
    @staticmethod
    def create_access_token(user_id: str, email: str, name: str, role: str) -> str:
        return jwt.encode({"sub": user_id, "email": email, "name": name, "role": role,
            "exp": datetime.now(timezone.utc) + timedelta(hours=8), "type": "access"},
            settings.SECRET_KEY, algorithm="HS256")
    @staticmethod
    def create_refresh_token(user_id: str) -> str:
        return jwt.encode({"sub": user_id, "exp": datetime.now(timezone.utc) + timedelta(days=30),
            "type": "refresh"}, settings.SECRET_KEY, algorithm="HS256")
    @staticmethod
    def decode_token(token: str) -> dict[str, Any]:
        try: return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        except JWTError as e: raise ValueError(f"Invalid token: {e}")
    async def authenticate(self, email: str, password: str) -> Optional[AdminUser]:
        stmt = select(AdminUser).where(AdminUser.email == email, AdminUser.is_active == True)
        user = (await self.db.execute(stmt)).scalar_one_or_none()
        if not user or not self.verify_password(password, user.password_hash): return None
        user.last_login_at = datetime.now(timezone.utc)
        await self.db.flush()
        return user
    async def create_user(self, email: str, password: str, name: str, role: str = "admin") -> AdminUser:
        user = AdminUser(email=email, password_hash=self.hash_password(password), name=name, role=role)
        self.db.add(user)
        await self.db.flush()
        return user
