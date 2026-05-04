"""Uploads API — admin file upload (images) to local UPLOAD_DIR."""
from __future__ import annotations

import os
import re
import secrets
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.api.v1.deps.dependencies import require_admin
from app.core.config import get_settings
from app.schemas.campaign import UploadOut

router = APIRouter()
settings = get_settings()

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".pdf"}
ALLOWED_MIME = {
    "image/png", "image/jpeg", "image/webp", "image/gif", "image/svg+xml", "application/pdf",
}
SAFE_NAME_RE = re.compile(r"[^a-zA-Z0-9._-]+")


def _safe_name(name: str) -> str:
    cleaned = SAFE_NAME_RE.sub("_", name).strip("._")
    return (cleaned or "file")[:120]


@router.post("/image", response_model=UploadOut, status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: UploadFile = File(...),
    _: str = Depends(require_admin),
):
    if file.content_type not in ALLOWED_MIME:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Тип файла {file.content_type} не разрешён",
        )

    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Расширение {ext} не разрешено",
        )

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    base = _safe_name(Path(file.filename or "image").stem)
    final_name = f"{base}-{secrets.token_hex(6)}{ext}"
    target = upload_dir / final_name

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    written = 0
    with target.open("wb") as out:
        while True:
            chunk = await file.read(64 * 1024)
            if not chunk:
                break
            written += len(chunk)
            if written > max_bytes:
                out.close()
                target.unlink(missing_ok=True)
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"Файл превышает лимит {settings.MAX_UPLOAD_SIZE_MB} МБ",
                )
            out.write(chunk)

    return UploadOut(
        url=f"/uploads/{final_name}",
        filename=final_name,
        size_bytes=written,
        content_type=file.content_type,
    )
