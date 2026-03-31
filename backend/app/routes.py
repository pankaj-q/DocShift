from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
import os
import re
import uuid

from app.database import get_db
from app.models import Conversion
from app.schemas import (
    ConversionResponse,
    ConversionListResponse,
    FormatsResponse,
    FormatInfo,
    HealthResponse,
    ConversionStatus
)
from app.conversion import ConversionService
from app.formats import get_supported_formats, is_conversion_supported, get_allowed_extensions
from app.config import settings

router = APIRouter()


MAGIC_BYTES = {
    b'%PDF': 'pdf',
    b'PK\x03\x04': 'docx',  # Also for zip, odt, pptx
    b'\x89PNG': 'png',
    b'\xff\xd8\xff': 'jpg',
    b'{\\rtf': 'rtf',
}


def sanitize_filename(filename: str) -> str:
    filename = os.path.basename(filename)
    filename = re.sub(r'[^\w\s\-\.]', '', filename)
    filename = filename[:255]
    return filename or 'unnamed_file'


def validate_uuid(value: str) -> bool:
    try:
        uuid.UUID(value)
        return True
    except ValueError:
        return False


def detect_file_type(content: bytes) -> Optional[str]:
    header = content[:10]
    for magic, file_type in MAGIC_BYTES.items():
        if header.startswith(magic):
            return file_type
    if header.strip().isascii() and len(header) > 10:
        return 'txt'
    return None


@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="healthy", version=settings.VERSION)


@router.get("/formats", response_model=FormatsResponse)
async def get_formats():
    formats = get_supported_formats()
    format_list = []
    
    for ext, info in formats.items():
        format_list.append(FormatInfo(
            extension=ext,
            name=info["name"],
            can_convert_from=info["can_convert_from"],
            can_convert_to=info["can_convert_to"]
        ))
    
    return FormatsResponse(formats=format_list)


@router.post("/convert", response_model=ConversionResponse, status_code=201)
async def convert_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    target_format: str = "pdf",
    db: AsyncSession = Depends(get_db)
):
    allowed_ext = get_allowed_extensions()
    
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    safe_filename = sanitize_filename(file.filename)
    file_ext = safe_filename.rsplit(".", 1)[-1].lower() if "." in safe_filename else ""
    
    if not file_ext or file_ext not in allowed_ext:
        raise HTTPException(
            status_code=400,
            detail=f"File format '{file_ext}' not supported. Supported formats: {', '.join(allowed_ext)}"
        )
    
    target_format = target_format.lower().strip()
    if target_format not in allowed_ext:
        raise HTTPException(
            status_code=400,
            detail=f"Target format '{target_format}' not supported. Supported formats: {', '.join(allowed_ext)}"
        )
    
    if not is_conversion_supported(file_ext, target_format):
        raise HTTPException(
            status_code=400,
            detail=f"Conversion from '{file_ext}' to '{target_format}' is not supported"
        )
    
    content = await file.read()
    
    if len(content) < 10:
        raise HTTPException(status_code=400, detail="File too small or empty")
    
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {settings.MAX_FILE_SIZE // (1024*1024)}MB"
        )
    
    detected_type = detect_file_type(content)
    if detected_type and detected_type != file_ext and file_ext not in ['docx', 'pptx', 'odt']:
        raise HTTPException(
            status_code=400,
            detail=f"File content does not match extension. Expected {file_ext}, detected {detected_type}"
        )
    
    service = ConversionService(db, settings.UPLOAD_DIR)
    
    conversion = await service.create_conversion(
        filename=safe_filename,
        file_content=content,
        original_format=file_ext,
        target_format=target_format
    )
    
    background_tasks.add_task(process_conversion_task, conversion.id, db)
    
    return ConversionResponse(
        id=conversion.id,
        filename=conversion.filename,
        original_format=conversion.original_format,
        target_format=conversion.target_format,
        status=ConversionStatus(conversion.status),
        progress=conversion.progress,
        file_size=conversion.file_size,
        download_url=None,
        error_message=None,
        created_at=conversion.created_at,
        completed_at=conversion.completed_at
    )


async def process_conversion_task(conversion_id: str, db: AsyncSession):
    service = ConversionService(db, settings.UPLOAD_DIR)
    await service.process_conversion(conversion_id)


@router.get("/conversions", response_model=ConversionListResponse)
async def list_conversions(
    limit: int = 50,
    offset: int = 0,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(Conversion).order_by(Conversion.created_at.desc())
    
    if status:
        query = query.where(Conversion.status == status)
    
    count_query = select(func.count(Conversion.id))
    if status:
        count_query = count_query.where(Conversion.status == status)
    
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    query = query.limit(limit).offset(offset)
    result = await db.execute(query)
    conversions = result.scalars().all()
    
    conversion_responses = []
    for conv in conversions:
        download_url = None
        if conv.status == "completed" and conv.converted_path and os.path.exists(conv.converted_path):
            download_url = f"/api/v1/download/{conv.id}"
        
        conversion_responses.append(ConversionResponse(
            id=conv.id,
            filename=conv.filename,
            original_format=conv.original_format,
            target_format=conv.target_format,
            status=ConversionStatus(conv.status),
            progress=conv.progress,
            file_size=conv.file_size,
            download_url=download_url,
            error_message=conv.error_message,
            created_at=conv.created_at,
            completed_at=conv.completed_at
        ))
    
    return ConversionListResponse(conversions=conversion_responses, total=total or 0)


@router.get("/conversions/{conversion_id}", response_model=ConversionResponse)
async def get_conversion(conversion_id: str, db: AsyncSession = Depends(get_db)):
    if not validate_uuid(conversion_id):
        raise HTTPException(status_code=400, detail="Invalid conversion ID format")
    
    result = await db.execute(
        select(Conversion).where(Conversion.id == conversion_id)
    )
    conversion = result.scalar_one_or_none()
    
    if not conversion:
        raise HTTPException(status_code=404, detail="Conversion not found")
    
    download_url = None
    if conversion.status == "completed" and conversion.converted_path and os.path.exists(conversion.converted_path):
        download_url = f"/api/v1/download/{conversion.id}"
    
    return ConversionResponse(
        id=conversion.id,
        filename=conversion.filename,
        original_format=conversion.original_format,
        target_format=conversion.target_format,
        status=ConversionStatus(conversion.status),
        progress=conversion.progress,
        file_size=conversion.file_size,
        download_url=download_url,
        error_message=conversion.error_message,
        created_at=conversion.created_at,
        completed_at=conversion.completed_at
    )


@router.get("/download/{conversion_id}")
async def download_file(conversion_id: str, db: AsyncSession = Depends(get_db)):
    if not validate_uuid(conversion_id):
        raise HTTPException(status_code=400, detail="Invalid conversion ID format")
    
    result = await db.execute(
        select(Conversion).where(Conversion.id == conversion_id)
    )
    conversion = result.scalar_one_or_none()
    
    if not conversion:
        raise HTTPException(status_code=404, detail="Conversion not found")
    
    if conversion.status != "completed":
        raise HTTPException(status_code=400, detail="File is not ready for download")
    
    if not conversion.converted_path or not os.path.exists(conversion.converted_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    output_filename = conversion.filename.rsplit(".", 1)[0] + "." + conversion.target_format
    
    return FileResponse(
        path=conversion.converted_path,
        filename=output_filename,
        media_type="application/octet-stream"
    )


@router.delete("/conversions/{conversion_id}")
async def delete_conversion(conversion_id: str, db: AsyncSession = Depends(get_db)):
    if not validate_uuid(conversion_id):
        raise HTTPException(status_code=400, detail="Invalid conversion ID format")
    
    result = await db.execute(
        select(Conversion).where(Conversion.id == conversion_id)
    )
    conversion = result.scalar_one_or_none()
    
    if not conversion:
        raise HTTPException(status_code=404, detail="Conversion not found")
    
    if conversion.file_path and os.path.exists(conversion.file_path):
        os.remove(conversion.file_path)
    
    if conversion.converted_path and os.path.exists(conversion.converted_path):
        os.remove(conversion.converted_path)
    
    await db.delete(conversion)
    await db.commit()
    
    return {"message": "Conversion deleted successfully"}
