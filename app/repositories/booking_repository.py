from sqlalchemy.orm import Session
from .. import models


def get_service(db: Session, service_id: int):
    return (
        db.query(models.Service)
        .filter(models.Service.id == service_id)
        .first()
    )

def get_availability(
    db: Session,
    provider_id: int,
    appointment_date,
    start_time,
    end_time,
):
    return (
        db.query(models.Availability)
        .filter(
            models.Availability.provider_id == provider_id,
            models.Availability.available_date == appointment_date,
            models.Availability.start_time <= start_time,
            models.Availability.end_time >= end_time,
        )
        .first()
    )

def get_existing_booking(
    db: Session,
    provider_id: int,
    appointment_date,
    start_time,
    end_time,
):
    return (
        db.query(models.Booking)
        .filter(
            models.Booking.provider_id == provider_id,
            models.Booking.appointment_date == appointment_date,
            models.Booking.start_time < end_time,
            models.Booking.end_time > start_time,
            models.Booking.status != "Cancelled",
        )
        .first()
    )

def save_booking(db: Session, booking):
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking