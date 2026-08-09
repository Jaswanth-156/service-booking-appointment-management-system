from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from ..dependencies.role_checker import RoleChecker
from ..database import get_db
from .. import models, schemas
from ..auth import get_current_user

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

@router.get("/admin",response_model=schemas.AdminDashboard,dependencies=[Depends(RoleChecker(["Admin"]))])
def admin_dashboard(db: Session = Depends(get_db)):
    total_customers = db.query(models.User).filter(models.User.role == "Customer").count()
    total_service_providers = db.query(models.User).filter(models.User.role == "Service Provider").count()
    total_services = db.query(models.Service).count()
    total_bookings = db.query(models.Booking).count()
    completed_bookings = (
        db.query(models.Booking)
        .filter(models.Booking.status == "Completed")
        .count()
    )
    cancelled_bookings = (
        db.query(models.Booking)
        .filter(models.Booking.status == "Cancelled")
        .count()
    )
    total_revenue = (
        db.query(func.sum(models.Payment.amount))
        .filter(models.Payment.payment_status == "Paid")
        .scalar()
        or 0
    )
    return {
        "total_customers": total_customers,
        "total_service_providers": total_service_providers,
        "total_services": total_services,
        "total_bookings": total_bookings,
        "completed_bookings": completed_bookings,
        "cancelled_bookings": cancelled_bookings,
        "total_revenue": total_revenue,
    }

@router.get("/provider",response_model=schemas.ProviderDashboard,dependencies=[Depends(RoleChecker(["Service Provider"]))])
def provider_dashboard(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = date.today()
    today_appointments = (
        db.query(models.Booking)
        .filter(
            models.Booking.provider_id == current_user.id,
            models.Booking.appointment_date == today,
        )
        .count()
    )
    upcoming_appointments = (
        db.query(models.Booking)
        .filter(
            models.Booking.provider_id == current_user.id,
            models.Booking.appointment_date > today,
        )
        .count()
    )
    completed_appointments = (
        db.query(models.Booking)
        .filter(
            models.Booking.provider_id == current_user.id,
            models.Booking.status == "Completed",
        )
        .count()
    )
    total_earnings = (
        db.query(func.sum(models.Payment.amount))
        .join(models.Booking)
        .filter(
            models.Booking.provider_id == current_user.id,
            models.Payment.payment_status == "Paid",
        )
        .scalar()
        or 0
    )
    average_rating = (
        db.query(func.avg(models.Review.rating))
        .filter(models.Review.provider_id == current_user.id)
        .scalar()
        or 0
    )
    return {
        "today_appointments": today_appointments,
        "upcoming_appointments": upcoming_appointments,
        "completed_appointments": completed_appointments,
        "total_earnings": total_earnings,
        "average_rating": average_rating,
    }