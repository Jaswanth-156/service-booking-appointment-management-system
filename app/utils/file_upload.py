import os
import shutil
from fastapi import UploadFile, HTTPException

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png"]

def upload_image(file: UploadFile):
    extension = os.path.splitext(file.filename)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG and PNG files are allowed."
        )
    file_path = os.path.join(
        UPLOAD_FOLDER,
        file.filename
    )
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return file_path