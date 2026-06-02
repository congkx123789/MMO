from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from datetime import datetime, timezone
import uuid

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models.models import ScheduledPost, ContentItem, Channel, ContentStatus
from app.schemas.content import SchedulePostRequest, ScheduledPostOut, TaskResponse

router = APIRouter(prefix="/scheduler", tags=["Scheduler"])


@router.post("/schedule", response_model=ScheduledPostOut, status_code=201)
async def schedule_post(
    payload: SchedulePostRequest,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    """Schedule a content item for publishing at a specific time."""
    # Verify content ownership
    result = await db.execute(
        select(ContentItem)
        .join(Channel, Channel.id == ContentItem.channel_id)
        .where(ContentItem.id == payload.content_item_id, Channel.owner_id == user_id)
    )
    content = result.scalar_one_or_none()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    if content.status not in [ContentStatus.READY, ContentStatus.DRAFT]:
        raise HTTPException(
            status_code=400,
            detail=f"Content must be READY or DRAFT to schedule. Current: {content.status.value}"
        )

    if payload.scheduled_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="scheduled_at must be in the future")

    post = ScheduledPost(
        channel_id=content.channel_id,
        content_item_id=payload.content_item_id,
        social_account_id=payload.social_account_id,
        platform=payload.platform,
        scheduled_at=payload.scheduled_at,
        status=ContentStatus.SCHEDULED,
    )
    db.add(post)
    await db.flush()
    await db.refresh(post)

    # Dispatch Celery ETA task
    try:
        from media_workers.tasks import publish_content_task
        publish_content_task.apply_async(
            kwargs={"scheduled_post_id": str(post.id)},
            eta=payload.scheduled_at,
        )
    except Exception:
        pass  # Task will be picked up by APScheduler as fallback

    return post


@router.get("/", response_model=List[ScheduledPostOut])
async def list_scheduled_posts(
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    result = await db.execute(
        select(ScheduledPost)
        .join(Channel, Channel.id == ScheduledPost.channel_id)
        .where(Channel.owner_id == user_id)
        .order_by(ScheduledPost.scheduled_at.asc())
    )
    return result.scalars().all()


@router.delete("/{post_id}", status_code=204)
async def cancel_scheduled_post(
    post_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    result = await db.execute(
        select(ScheduledPost)
        .join(Channel, Channel.id == ScheduledPost.channel_id)
        .where(ScheduledPost.id == post_id, Channel.owner_id == user_id)
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Scheduled post not found")
    if post.status == ContentStatus.PUBLISHED:
        raise HTTPException(status_code=400, detail="Cannot cancel an already published post")
    await db.delete(post)
