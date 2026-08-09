from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from .. import models, schemas
from ..auth import get_current_user
from ..dependencies.role_checker import RoleChecker

router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)

@router.post("/",response_model=schemas.ReviewResponse,dependencies=[Depends(RoleChecker(["Customer"]))])
def create_review(
    review: schemas.ReviewCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    booking = (db.query(models.Booking).filter(models.Booking.id == review.booking_id).first())
    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )
    if booking.customer_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can review only your own booking."
        )
    if booking.status != "Completed":
        raise HTTPException(
            status_code=400,
            detail="Review can only be added after the booking is completed."
        )
    existing_review = (
        db.query(models.Review)
        .filter(models.Review.booking_id == review.booking_id)
        .first()
        )
    if existing_review:
        raise HTTPException(
            status_code=400,
            detail="Review already submitted for this booking."
        )
    if review.rating < 1 or review.rating > 5:
        raise HTTPException(
            status_code=400,
            detail="Rating must be between 1 and 5."
        )
    new_review = models.Review(
        booking_id=review.booking_id,
        provider_id=booking.provider_id,
        rating=review.rating,
        review=review.review
    )
    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    return new_review

@router.get("/provider/{provider_id}")
def get_provider_reviews(provider_id: int,db: Session = Depends(get_db)):
    reviews = (
        db.query(models.Review)
        .filter(models.Review.provider_id == provider_id)
        .all()
    )
    average = (
        db.query(func.avg(models.Review.rating))
        .filter(models.Review.provider_id == provider_id)
        .scalar()
    )
    return {
        "average_rating": average,
        "reviews": reviews
    }

@router.put("/{id}", response_model=schemas.ReviewResponse)
def update_review(id: int,review: schemas.ReviewCreate,db: Session = Depends(get_db)):
    db_review = (
        db.query(models.Review)
        .filter(models.Review.id == id)
        .first()
    )

    if db_review is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )
    db_review.rating = review.rating
    db_review.review = review.review
    db.commit()
    db.refresh(db_review)

    return db_review

@router.delete("/{id}")
def delete_review(id: int,db: Session = Depends(get_db)):
    review = (db.query(models.Review).filter(models.Review.id == id).first())
    if review is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )
    db.delete(review)
    db.commit()

    return {
        "message": "Review deleted successfully"
    }