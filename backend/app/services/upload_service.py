from __future__ import annotations

import os
import secrets
import uuid
from io import BytesIO
from typing import Any, Optional
from uuid import UUID

from PIL import Image

from app.core.config import settings
from app.services.base import BaseService


class UploadService(BaseService):
    def __init__(self, db: Any = None):
        super().__init__(db)

    async def upload_image(
        self, file: Any, folder: str = "general"
    ) -> dict:
        contents = await file.read()
        filename = self._generate_filename(file.filename or "image.jpg")
        ext = os.path.splitext(filename)[1].lower()

        thumbnail_bytes = self._create_thumbnail(contents)

        url = f"https://{settings.AWS_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com/{folder}/{filename}"
        thumbnail_url = f"https://{settings.AWS_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com/{folder}/thumb_{filename}"

        try:
            img = Image.open(BytesIO(contents))
            width, height = img.size
        except Exception:
            width, height = 0, 0

        return {
            "url": url,
            "thumbnail_url": thumbnail_url,
            "width": width,
            "height": height,
            "filename": filename,
            "size": len(contents),
        }

    async def upload_video(
        self, file: Any, folder: str = "videos"
    ) -> dict:
        contents = await file.read()
        filename = self._generate_filename(file.filename or "video.mp4")

        url = f"https://{settings.AWS_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com/{folder}/{filename}"

        return {
            "url": url,
            "filename": filename,
            "size": len(contents),
            "duration": 0,
        }

    async def upload_file(
        self, file: Any, folder: str = "files"
    ) -> dict:
        contents = await file.read()
        filename = self._generate_filename(file.filename or "file.bin")

        url = f"https://{settings.AWS_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com/{folder}/{filename}"

        return {
            "url": url,
            "filename": filename,
            "size": len(contents),
        }

    async def upload_avatar(self, user_id: UUID, file: Any) -> str:
        result = await self.upload_image(file, "avatars")
        return result["url"]

    async def upload_cover(self, user_id: UUID, file: Any) -> str:
        result = await self.upload_image(file, "covers")
        return result["url"]

    async def delete_file(self, url: str) -> None:
        pass

    def _generate_filename(self, original_name: str) -> str:
        ext = os.path.splitext(original_name)[1] or ".jpg"
        random_name = secrets.token_hex(16)
        return f"{random_name}{ext}"

    def _create_thumbnail(
        self, image_data: bytes, size: tuple = (300, 300)
    ) -> bytes:
        try:
            img = Image.open(BytesIO(image_data))
            img.thumbnail(size, Image.LANCZOS)
            buf = BytesIO()
            img.save(buf, format="JPEG", quality=85)
            return buf.getvalue()
        except Exception:
            return image_data
