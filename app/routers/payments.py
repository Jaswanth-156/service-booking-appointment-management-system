from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..auth import get_current_user
from ..dependencies.role_checker import RoleChecker

router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)

@router.post("/",response_model=schemas.PaymentResponse,dependencies=[Depends(RoleChecker(["Customer"]))])
def create_payment(
    payment: schemas.PaymentCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    booking = (db.query(models.Booking).filter(models.Booking.id == payment.booking_id).first())
    if booking.customer_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can pay only for your own bookings."
        )
    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )
    if payment.amount != booking.total_amount:
        raise HTTPException(
            status_code=400,
            detail="Invalid payment amount."
        )
    existing_payment = (
    db.query(models.Payment)
    .filter(
        models.Payment.booking_id == payment.booking_id,
        models.Payment.payment_status == "Paid"
    )
    .first()
    )
    if existing_payment:
        raise HTTPException(
            status_code=400,
            detail="Payment already completed."
        )
    new_payment = models.Payment(
        booking_id=payment.booking_id,
        amount=payment.amount,
        payment_method=payment.payment_method,
        payment_status="Paid"
    )
    db.add(new_payment)
    db.commit()
    db.refresh(new_payment)

    return new_payment

@router.get("/{id}", response_model=schemas.PaymentResponse)
def get_payment(id: int,db: Session = Depends(get_db)):
    payment = (db.query(models.Payment).filter(models.Payment.id == id).first())
    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )
    return payment

@router.post("/{id}/refund", response_model=schemas.PaymentResponse)
def refund_payment(id: int,db: Session = Depends(get_db)):
    payment = (db.query(models.Payment).filter(models.Payment.id == id).first())
    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )
    payment.payment_status = "Refunded"
    db.commit()
    db.refresh(payment)
    return payment