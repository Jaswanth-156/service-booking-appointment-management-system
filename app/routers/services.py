from fastapi import APIRouter, Depends, HTTPException,UploadFile,File
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..repositories import service_repository
from ..services import service_service
from ..dependencies.role_checker import RoleChecker
from ..utils.file_upload import upload_image

router = APIRouter(
    prefix="/services",
    tags=["Services"]
)

@router.post("/",response_model=schemas.ServiceResponse,dependencies=[Depends(RoleChecker(["Admin", "Service Provider"]))])
def create_service(service: schemas.ServiceCreate,db: Session = Depends(get_db)):
    new_service = models.Service(
        service_name=service.service_name,
        description=service.description,
        category=service.category,
        duration=service.duration,
        price=service.price
    )

    db.add(new_service)
    db.commit()
    db.refresh(new_service)

    return new_service

@router.get("/", response_model=list[schemas.ServiceResponse])
def get_services(
    search: str = None,
    category: str = None,
    min_price: float = None,
    max_price: float = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
):
    return service_service.get_all_services(
        db=db,
        search=search,
        category=category,
        min_price=min_price,
        max_price=max_price,
        skip=skip,
        limit=limit,
    )

@router.get("/{id}", response_model=schemas.ServiceResponse)
def get_service(id: int,db: Session = Depends(get_db)):
    service = (
        db.query(models.Service)
        .filter(models.Service.id == id)
        .first()
    )
    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Service not found"
        )
    return service

@router.put("/{id}",response_model=schemas.ServiceResponse,dependencies=[Depends(RoleChecker(["Admin", "Service Provider"]))])
def update_service(id: int,service: schemas.ServiceCreate,db: Session = Depends(get_db)):
    db_service = (
        db.query(models.Service)
        .filter(models.Service.id == id)
        .first()
    )
    if db_service is None:
        raise HTTPException(
            status_code=404,
            detail="Service not found"
        )
    db_service.service_name = service.service_name
    db.commit()
    db.refresh(db_service)

    return db_service

@router.delete("/{id}",dependencies=[Depends(RoleChecker(["Admin", "Service Provider"]))])
def delete_service(id: int,db: Session = Depends(get_db)):
    service = (
        db.query(models.Service)
        .filter(models.Service.id == id)
        .first()
    )
    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Service not found"
        )
    db.delete(service)
    db.commit()

    return {
        "message": "Service deleted successfully"
    }

@router.post("/{service_id}/upload-image",dependencies=[Depends(RoleChecker(["Admin", "Service Provider"]))])
def upload_service_image(
    service_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    service = service_service.get_service_by_id(
        db,
        service_id,
    )
    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Service not found"
        )
    image_path = upload_image(file)

    return service_service.upload_service_image(
        db,
        service,
        image_path,
    )