from fastapi import HTTPException
from ..repositories import booking_repository
from .. import models

def create_booking(db, booking, current_user):
    service = booking_repository.get_service(db, booking.service_id)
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
    existing_booking = booking_repository.get_existing_booking(
        db,
        service.provider_id,
        booking.appointment_date,
        booking.start_time,
        booking.end_time,
    )
    if existing_booking:
        raise HTTPException(
            status_code=400,
            detail="This time slot is already booked."
        )
    availability = booking_repository.get_availability(
        db,
        service.provider_id,
        booking.appointment_date,
        booking.start_time,
        booking.end_time,
    )
    if availability is None:
        raise HTTPException(
            status_code=400,
            detail="Provider is not available for this time slot."
        )
    new_booking = models.Booking(
        customer_id=current_user.id,
        service_id=booking.service_id,
        provider_id=service.provider_id,
        appointment_date=booking.appointment_date,
        start_time=booking.start_time,
        end_time=booking.end_time,
        total_amount=booking.total_amount,
    )

    return booking_repository.save_booking(db, new_booking)