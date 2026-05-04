"""Settings API — public site config + admin key/value editor."""
from __future__ import annotations
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps.dependencies import require_admin
from app.core.database import get_db
from app.schemas.setting import PublicSettingsOut, SettingListOut, SettingOut, SettingUpsert
from app.services.settings_service import SettingsService

router = APIRouter()


@router.get("/public", response_model=PublicSettingsOut)
async def public_settings(db: AsyncSession = Depends(get_db)):
    return PublicSettingsOut(settings=await SettingsService(db).public_settings())


@router.get("", response_model=SettingListOut)
async def admin_list_settings(
    category: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    rows = await SettingsService(db).list(category=category)
    return SettingListOut(items=[SettingOut.model_validate(r) for r in rows])


@router.get("/{key}", response_model=SettingOut)
async def admin_get_setting(
    key: str,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(require_admin),
):
    row = await SettingsService(db).get(key)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Setting not found")
    return SettingOut.model_validate(row)


@router.put("/{key}", response_model=SettingOut)
async def admin_upsert_setting(
    key: str,
    payload: SettingUpsert,
    db: AsyncSession = Depends(get_db),
    actor: str = Depends(require_admin),
):
    row = await SettingsService(db).set(
        key,
        payload.value,
        category=payload.category,
        description=payload.description,
        actor=actor,
    )
    return SettingOut.model_validate(row)
