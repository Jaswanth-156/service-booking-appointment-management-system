from fastapi import APIRouter, Depends, HTTPException,BackgroundTasks
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..auth import get_current_user
from ..dependencies.role_checker import RoleChecker
from ..background_tasks import booking_notification
from ..services import booking_service

router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"]
)

@router.post("/",response_model=schemas.BookingResponse,dependencies=[Depends(RoleChecker(["Customer"]))])
def create_booking(
    booking: schemas.BookingCreate,
    background_tasks: BackgroundTasks,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = (
    db.query(models.Service)
    .filter(models.Service.id == booking.service_id)
    .first()
)
    if service is None:
        raise HTTPException(
        status_code=404,
        detail="Service not found"
    )
    if service.status is False:
        raise HTTPException(
        status_code=400,
        detail="Service is not available"
    )
    existing_booking = (
        db.query(models.Booking)
        .filter(
            models.Booking.provider_id == service.provider_id,
            models.Booking.appointment_date == booking.appointment_date,
            models.Booking.start_time < booking.end_time,
            models.Booking.end_time > booking.start_time,
            models.Booking.status != "Cancelled"
        )
        .first()
    )
    if existing_booking:
        raise HTTPException(
            status_code=400,
            detail="This time slot is already booked."
        )
    new_booking = models.Booking(
        customer_id=current_user.id,
        service_id=booking.service_id,
        provider_id=service.provider_id,
        appointment_date=booking.appointment_date,
        start_time=booking.start_time,
        end_time=booking.end_time,
        total_amount=booking.total_amount
    )
    availability = (
        db.query(models.Availability)
        .filter(
            models.Availability.provider_id == service.provider_id,
            models.Availability.available_date == booking.appointment_date,
            models.Availability.start_time <= booking.start_time,
            models.Availability.end_time >= booking.end_time,
        )
        .first()
    )
    if availability is None:
        raise HTTPException(
            status_code=400,
            detail="Provider is not available for this time slot."
        )
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    notification = models.Notification(
        user_id=current_user.id,
        title="Booking Created",
        message=f"Your booking for '{service.service_name}' has been created successfully."
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    background_tasks.add_task(
    booking_notification,
    current_user.id,
    booking.service_id,
    )

    return new_booking


@router.get("/", response_model=list[schemas.BookingResponse])
def get_bookings(db: Session = Depends(get_db)):
    return db.query(models.Booking).all()

@router.get("/history",response_model=list[schemas.BookingResponse],dependencies=[Depends(RoleChecker(["Customer"]))])
def booking_history(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.Booking)
        .filter(
            models.Booking.customer_id == current_user.id,
            models.Booking.status.in_(["Completed", "Cancelled"])
        )
        .all()
    )

@router.get("/upcoming",response_model=list[schemas.BookingResponse],dependencies=[Depends(RoleChecker(["Service Provider"]))])
def upcoming_bookings(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import date

    return (
        db.query(models.Booking)
        .filter(
            models.Booking.provider_id == current_user.id,
            models.Booking.appointment_date >= date.today(),
            models.Booking.status.in_(["Pending", "Confirmed"])
        )
        .all()
    )

@router.get("/{id}", response_model=schemas.BookingResponse)
def get_booking(id: int,db: Session = Depends(get_db)):
    booking = (db.query(models.Booking).filter(models.Booking.id == id).first())
    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )
    return booking

@router.put("/{id}/confirm", response_model=schemas.BookingResponse)
def confirm_booking(
    id: int,
    db: Session = Depends(get_db)
):
    booking = (
        db.query(models.Booking)
        .filter(models.Booking.id == id)
        .first()
    )
    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )
    booking.status = "Confirmed"
    db.commit()
    db.refresh(booking)
    notification = models.Notification(
        user_id=booking.customer_id,
        title="Booking Confirmed",
        message="Your booking has been confirmed."
    )
    db.add(notification)
    db.commit()

    return booking

@router.put("/{id}/reject", response_model=schemas.BookingResponse)
def reject_booking(id: int,db: Session = Depends(get_db)):
    booking = (db.query(models.Booking).filter(models.Booking.id == id).first())
    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )
    booking.status = "Rejected"
    db.commit()
    db.refresh(booking)

    return booking

@router.put("/{id}/cancel", response_model=schemas.BookingResponse)
def cancel_booking(
    id: int,
    db: Session = Depends(get_db)
):
    booking = (
        db.query(models.Booking)
        .filter(models.Booking.id == id)
        .first()
    )
    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )
    booking.status = "Cancelled"
    db.commit()
    db.refresh(booking)
    notification = models.Notification(
        user_id=booking.customer_id,
        title="Booking Cancelled",
        message="Your booking has been cancelled."
    )
    db.add(notification)
    db.commit()

    return booking

@router.put("/{id}/complete", response_model=schemas.BookingResponse)
def complete_booking(id: int,db: Session = Depends(get_db)):
    booking = (db.query(models.Booking).filter(models.Booking.id == id).first())
    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )
    booking.status = "Completed"
    db.commit()
    db.refresh(booking)

    return booking

@router.put("/{id}/reschedule", response_model=schemas.BookingResponse)
def reschedule_booking(
    id: int,
    booking: schemas.BookingReschedule,
    db: Session = Depends(get_db)
):
    db_booking = (
        db.query(models.Booking)
        .filter(models.Booking.id == id)
        .first()
    )
    if db_booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )
    db_booking.appointment_date = booking.appointment_date
    db_booking.start_time = booking.start_time
    db_booking.end_time = booking.end_time
    db_booking.status = "Pending"
    db.commit()
    db.refresh(db_booking)
    notification = models.Notification(
        user_id=db_booking.customer_id,
        title="Booking Rescheduled",
        message="Your booking has been rescheduled successfully."
    )
    db.add(notification)
    db.commit()

    return db_booking



