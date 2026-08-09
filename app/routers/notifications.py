from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..auth import get_current_user

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)

@router.post("/", response_model=schemas.NotificationResponse)
def create_notification(
    notification: schemas.NotificationCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    new_notification = models.Notification(
        user_id=current_user.id,
        title=notification.title,
        message=notification.message
    )
    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)

    return new_notification

@router.get("/", response_model=list[schemas.NotificationResponse])
def get_notifications(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.Notification)
        .filter(models.Notification.user_id == current_user.id)
        .all()
    )

@router.put("/{id}/read", response_model=schemas.NotificationResponse)
def mark_as_read(
    id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notification = (
    db.query(models.Notification)
        .filter(
            models.Notification.id == id,
            models.Notification.user_id == current_user.id
        )
        .first()
    )
    if notification is None:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
)
    notification.is_read = True
    db.commit()
    db.refresh(notification)

    return notification