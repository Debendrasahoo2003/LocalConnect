from fastapi import APIRouter, Depends, UploadFile, File, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.response import success_response, APIResponse
from app.services.upload_service import UploadService
from app.models.user import User

router = APIRouter()


@router.post("/image", response_model=APIResponse, status_code=201)
async def upload_image(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UploadService(db)
    result = await service.upload_image(file, "uploads")
    return success_response(data=result, message="Image uploaded")


@router.post("/images", response_model=APIResponse, status_code=201)
async def upload_images(files: list[UploadFile] = File(...), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UploadService(db)
    results = []
    for file in files:
        result = await service.upload_image(file, "uploads")
        results.append(result)
    return success_response(data=results, message="Images uploaded")


@router.post("/video", response_model=APIResponse, status_code=201)
async def upload_video(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UploadService(db)
    result = await service.upload_video(file, "videos")
    return success_response(data=result, message="Video uploaded")


@router.post("/file", response_model=APIResponse, status_code=201)
async def upload_file(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UploadService(db)
    result = await service.upload_file(file, "files")
    return success_response(data=result, message="File uploaded")


@router.post("/avatar", response_model=APIResponse, status_code=201)
async def upload_avatar(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UploadService(db)
    url = await service.upload_avatar(current_user.id, file)
    return success_response(data={"url": url}, message="Avatar uploaded")


@router.post("/cover", response_model=APIResponse, status_code=201)
async def upload_cover(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UploadService(db)
    url = await service.upload_cover(current_user.id, file)
    return success_response(data={"url": url}, message="Cover image uploaded")


@router.delete("/", response_model=APIResponse)
async def delete_file(url: str = Body(..., embed=True), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UploadService(db)
    await service.delete_file(url)
    return success_response(message="File deleted")
