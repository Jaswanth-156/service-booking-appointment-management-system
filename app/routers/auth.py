from fastapi import APIRouter, Depends, HTTPException, status,UploadFile,File
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas, auth
from ..services import auth_service
from fastapi.security import OAuth2PasswordRequestForm
from ..auth import get_current_user 
from ..utils.file_upload import upload_image 

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/register",response_model=schemas.UserResponse,status_code=status.HTTP_201_CREATED,)
def register(user: schemas.UserCreate,db: Session = Depends(get_db),):
    new_user = auth_service.register_user(db,user)
    if new_user is None:
        raise HTTPException(
            status_code=400,
            detail="Email already registered",
        )

    return new_user

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(),db: Session = Depends(get_db), ):
    result = auth_service.login_user(
        db,
        form_data.username,
        form_data.password,
    )
    if result is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    return result

@router.get(
    "/profile",
    response_model=schemas.UserResponse
)
def get_profile(current_user=Depends(get_current_user),db: Session = Depends(get_db)):
    return auth_service.get_profile(
        db,
        current_user
    )

@router.put("/profile",response_model=schemas.UserResponse)
def update_profile(user: schemas.UserUpdate,current_user=Depends(get_current_user),db: Session = Depends(get_db)):
    return auth_service.update_profile(
        db,
        current_user,
        user,
    )

@router.put("/change-password")
def change_password(password_data: schemas.ChangePassword,current_user=Depends(get_current_user),db: Session = Depends(get_db),):
    result = auth_service.update_password(
        db,
        current_user,
        password_data,
    )
    if result is None:
        raise HTTPException(
            status_code=400,
            detail="Old password is incorrect",
        )
    return {
        "message": "Password changed successfully"
    }

@router.post("/upload-profile-image")
def upload_profile_image(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    image_path = upload_image(file)
    current_user.profile_image = image_path
    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile image uploaded successfully",
        "image_path": image_path
    }