from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models.models import ContentItem, Channel, ContentStatus
from app.schemas.content import (
    ContentGenerateRequest, ContentItemOut, TaskResponse
)

router = APIRouter(prefix="/content", tags=["Content"])


@router.post("/generate", response_model=TaskResponse, status_code=202)
async def generate_content(
    payload: ContentGenerateRequest,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    """
    Kick off the full content pipeline:
    1. AI Script Generation (LLM Router)
    2. TTS (Celery Task)
    3. Image/Video Generation (Celery Task)
    4. FFmpeg Render (Celery Task)
    """
    # Verify channel ownership
    result = await db.execute(
        select(Channel).where(Channel.id == payload.channel_id, Channel.owner_id == user_id)
    )
    channel = result.scalar_one_or_none()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    # Create content item as PENDING
    content = ContentItem(
        channel_id=payload.channel_id,
        title=payload.topic,
        status=ContentStatus.PENDING,
    )
    db.add(content)
    await db.flush()
    await db.refresh(content)

    # Dispatch Celery task via send_task to avoid importing worker modules in API container
    try:
        from app.core.celery import celery_app
        task = celery_app.send_task(
            "media_workers.tasks.generate_content_pipeline",
            kwargs={
                "content_id": str(content.id),
                "channel_id": str(payload.channel_id),
                "topic": payload.topic,
                "style": payload.style,
                "duration_seconds": payload.duration_seconds,
                "platform": payload.platform.value,
                "extra_instructions": payload.extra_instructions,
            }
        )
        content.celery_task_id = task.id
        content.status = ContentStatus.PROCESSING
    except Exception as e:
        # If broker not reachable, still create the item
        content.status = ContentStatus.PENDING
        return TaskResponse(
            task_id=str(content.id),
            status="queued",
            message=f"Content queued. Worker unavailable: {str(e)[:100]}",
        )

    await db.flush()
    return TaskResponse(
        task_id=task.id,
        status="processing",
        message="Content pipeline started. Check /content/{id}/status for updates.",
    )


@router.get("/", response_model=List[ContentItemOut])
async def list_content(
    channel_id: uuid.UUID | None = None,
    status: ContentStatus | None = None,
    limit: int = 20,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    query = (
        select(ContentItem)
        .join(Channel, Channel.id == ContentItem.channel_id)
        .where(Channel.owner_id == user_id)
    )
    if channel_id:
        query = query.where(ContentItem.channel_id == channel_id)
    if status:
        query = query.where(ContentItem.status == status)
    query = query.order_by(ContentItem.created_at.desc()).limit(limit).offset(offset)

    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{content_id}", response_model=ContentItemOut)
async def get_content(
    content_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    result = await db.execute(
        select(ContentItem)
        .join(Channel, Channel.id == ContentItem.channel_id)
        .where(ContentItem.id == content_id, Channel.owner_id == user_id)
    )
    content = result.scalar_one_or_none()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    return content


@router.get("/{content_id}/status")
async def get_content_status(
    content_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    result = await db.execute(
        select(ContentItem)
        .join(Channel, Channel.id == ContentItem.channel_id)
        .where(ContentItem.id == content_id, Channel.owner_id == user_id)
    )
    content = result.scalar_one_or_none()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    celery_status = None
    if content.celery_task_id:
        try:
            from celery.result import AsyncResult
            from media_workers.tasks import celery_app
            ar = AsyncResult(content.celery_task_id, app=celery_app)
            celery_status = {
                "state": ar.state,
                "info": str(ar.info) if ar.info else None,
            }
        except Exception:
            pass

    return {
        "content_id": str(content.id),
        "status": content.status.value,
        "celery_task_id": content.celery_task_id,
        "celery_status": celery_status,
        "video_path": content.video_path,
        "audio_path": content.audio_path,
    }
