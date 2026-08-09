from sqlalchemy.orm import Session
from ..repositories import service_repository


def get_all_services(db: Session,search: str = None,category: str = None,min_price: float = None,max_price: float = None,skip: int = 0,limit: int = 10,):
    return service_repository.get_all_services(
        db=db,
        search=search,
        category=category,
        min_price=min_price,
        max_price=max_price,
        skip=skip,
        limit=limit,
    )

def upload_service_image(db: Session,service,image_path: str):
    return service_repository.upload_service_image(
        db,
        service,
        image_path,
    )

def get_service_by_id(db: Session,service_id: int,):
    return service_repository.get_service_by_id(
        db,
        service_id,
    )