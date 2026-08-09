from sqlalchemy.orm import Session
from .. import models


def get_all_services(db: Session,search: str = None,category: str = None,min_price: float = None,max_price: float = None,skip: int = 0,limit: int = 10):
    query = db.query(models.Service)
    if search:
        query = query.filter(
            models.Service.service_name.ilike(f"%{search}%")
        )
    if category:
        query = query.filter(
            models.Service.category == category
        )
    if min_price is not None:
        query = query.filter(
            models.Service.price >= min_price
        )
    if max_price is not None:
        query = query.filter(
            models.Service.price <= max_price
        )
    return query.offset(skip).limit(limit).all()

def upload_service_image(db: Session,service,image_path: str):
    service.service_image = image_path

    db.commit()
    db.refresh(service)

    return service

def get_service_by_id(db: Session, service_id: int):
    return (
        db.query(models.Service)
        .filter(models.Service.id == service_id)
        .first()
    )