from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.dependencies.role_checker import RoleChecker
from ..database import get_db
from ..import models,schemas
from ..auth import get_current_user

router = APIRouter(
    prefix="/availability",
    tags=["Availability"]
)

@router.post("/",response_model=schemas.AvailabilityResponse,dependencies=[Depends(RoleChecker(["Service Provider"]))])
def create_availability(
    availability: schemas.AvailabilityCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing_slot = (
    db.query(models.Availability)
    .filter(
        models.Availability.provider_id == current_user.id,
        models.Availability.available_date == availability.available_date,
        models.Availability.start_time < availability.end_time,
        models.Availability.end_time > availability.start_time,
    )
    .first()
)
    if existing_slot:
        raise HTTPException(
            status_code=400,
            detail="Time slot overlaps with existing availability."
        )
    new_availability = models.Availability(
            provider_id=current_user.id,
            available_date=availability.available_date,
            start_time=availability.start_time,
            end_time=availability.end_time,
            slot_duration=availability.slot_duration,
        )
    db.add(new_availability)
    db.commit()
    db.refresh(new_availability)

    return new_availability

@router.get("/", response_model=list[schemas.AvailabilityResponse])
def get_all_availability(
    db: Session = Depends(get_db)
):
    return db.query(models.Availability).all()


@router.get("/{id}", response_model=schemas.AvailabilityResponse)
def get_availability(id: int,db: Session = Depends(get_db)):
    availability = (db.query(models.Availability).filter(models.Availability.id == id).first())
    if availability is None:
        raise HTTPException(
            status_code=404,
            detail="Availability not found"
        )
    return availability


@router.put("/{id}",response_model=schemas.AvailabilityResponse,dependencies=[Depends(RoleChecker(["Service Provider"]))])
def update_availability(
    id: int,
    availability: schemas.AvailabilityCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db_availability = (
        db.query(models.Availability)
        .filter(
            models.Availability.id == id,
            models.Availability.provider_id == current_user.id
        )
        .first()
    )
    if db_availability is None:
        raise HTTPException(
            status_code=404,
            detail="Availability not found"
        )
    existing_slot = (
        db.query(models.Availability)
        .filter(
            models.Availability.provider_id == current_user.id,
            models.Availability.available_date == availability.available_date,
            models.Availability.id != id,
            models.Availability.start_time < availability.end_time,
            models.Availability.end_time > availability.start_time,
        )
        .first()
    )
    if existing_slot:
        raise HTTPException(
            status_code=400,
            detail="Time slot overlaps with existing availability."
        )
    db_availability.available_date = availability.available_date
    db_availability.start_time = availability.start_time
    db_availability.end_time = availability.end_time
    db_availability.slot_duration = availability.slot_duration
    db.commit()
    db.refresh(db_availability)

    return db_availability


@router.delete("/{id}",dependencies=[Depends(RoleChecker(["Service Provider"]))])
def delete_availability(id: int,db: Session = Depends(get_db)):
    availability = (db.query(models.Availability).filter(models.Availability.id == id).first())

    if availability is None:
        raise HTTPException(
            status_code=404,
            detail="Availability not found"
        )
    db.delete(availability)
    db.commit()

    return {
        "message": "Availability deleted successfully"
    }