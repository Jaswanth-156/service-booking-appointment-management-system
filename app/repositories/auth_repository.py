from sqlalchemy.orm import Session
from .. import models

def get_user_by_email(db: Session, email: str):
    return (
        db.query(models.User)
        .filter(models.User.email == email)
        .first()
    )

def create_user(db: Session, user: models.User):
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_profile(db: Session, email: str):
    return (
        db.query(models.User)
        .filter(models.User.email == email)
        .first()
    )

def update_user_profile(db: Session,current_user,user):
    current_user.full_name = user.full_name
    current_user.email = user.email

    db.commit()
    db.refresh(current_user)

    return current_user

def change_password(db: Session,current_user,new_hashed_password: str,):
    current_user.hashed_password = new_hashed_password

    db.commit()
    db.refresh(current_user)

    return current_user