from fastapi import FastAPI
from .routers import auth,services,availability,bookings,payments,reviews,notifications,dashboard
from .database import Base, engine
from . import models

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Service Booking & Appointment Management System",
    version="1.0.0",
)
app.include_router(auth.router)
app.include_router(services.router)
app.include_router(availability.router)
app.include_router(bookings.router)
app.include_router(payments.router)
app.include_router(reviews.router)
app.include_router(notifications.router)
app.include_router(dashboard.router)
