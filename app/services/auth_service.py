from sqlalchemy.orm import Session
from ..repositories import auth_repository
from .. import auth, models

def register_user(db: Session, user):
    existing_user = auth_repository.get_user_by_email(db,user.email)
    if existing_user:
        return None
    hashed_password = auth.hash_password(
        user.password
    )
    new_user = models.User(
        full_name=user.full_name,
        email=user.email,
        hashed_password=hashed_password,
        role=user.role,
    )
    return auth_repository.create_user(
        db,
        new_user
    )

def login_user(db: Session, email: str, password: str):
    db_user = auth_repository.get_user_by_email(db,email,)
    if not db_user:
        return None
    if not auth.verify_password(
        password,
        db_user.hashed_password,
    ):
        return None
    access_token = auth.create_access_token(
        data={"sub": db_user.email}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }

def get_profile(db: Session, current_user):
    return auth_repository.get_user_profile(
        db,
        current_user.email
    )

def update_profile(db: Session,current_user,user):
    return auth_repository.update_user_profile(
        db,
        current_user,
        user,
    )

def update_password(db: Session,current_user,password_data,):
    if not auth.verify_password(
        password_data.old_password,
        current_user.hashed_password,
    ):
        return None
    new_hashed_password = auth.hash_password(
        password_data.new_password
    )
    return auth_repository.change_password(
        db,
        current_user,
        new_hashed_password,
    )