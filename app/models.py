from sqlalchemy import Column, Integer, String, DateTime,Float,Boolean,ForeignKey,Date,Time
from sqlalchemy.sql import func
from .database import Base
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String(30), nullable=False, default="Customer")
    profile_image = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True),server_default=func.now())
    services = relationship("Service", back_populates="provider")
    appointments = relationship("Appointment",back_populates="customer")
    availabilities = relationship("Availability",back_populates="provider")
    reviews = relationship("Review",back_populates="provider")
    notifications = relationship("Notification",back_populates="user")

class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    service_name = Column(String(100), nullable=False)
    description = Column(String(255), nullable=True)
    category = Column(String(100), nullable=True)
    duration = Column(Integer, nullable=True) 
    price = Column(Float, nullable=True)
    status = Column(Boolean, default=True)
    provider_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    provider = relationship("User", back_populates="services")
    appointments = relationship("Appointment",back_populates="service")
    service_image = Column(String, nullable=True)
    
class Appointment(Base):
    __tablename__ = "appointments"
    id = Column(Integer, primary_key=True, index=True)
    appointment_date = Column(Date, nullable=False)
    appointment_time = Column(Time, nullable=False)
    status = Column(String(30), default="Pending")
    customer_id = Column(Integer, ForeignKey("users.id"))
    service_id = Column(Integer, ForeignKey("services.id"))
    created_at = Column(DateTime(timezone=True),server_default=func.now())
    customer = relationship("User", back_populates="appointments")
    service = relationship("Service", back_populates="appointments")

class Availability(Base):
    __tablename__ = "availability"
    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    available_date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    slot_duration = Column(Integer, nullable=False)
    status = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True),server_default=func.now())
    provider = relationship("User",back_populates="availabilities")

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False)
    provider_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    appointment_date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    total_amount = Column(Float, nullable=False)
    status = Column(String(30), default="Pending")
    created_at = Column(DateTime(timezone=True),server_default=func.now())
    customer = relationship("User",foreign_keys=[customer_id])
    provider = relationship("User",foreign_keys=[provider_id])
    service = relationship("Service")
    payments = relationship("Payment",back_populates="booking")
    reviews = relationship("Review",back_populates="booking")

class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer,ForeignKey("bookings.id"),nullable=False)
    amount = Column(Float, nullable=False)
    payment_method = Column(String(50),nullable=False)
    payment_status = Column(String(30),default="Pending")
    payment_date = Column(DateTime(timezone=True),server_default=func.now())
    booking = relationship("Booking",back_populates="payments")

class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer,ForeignKey("bookings.id"),nullable=False)
    provider_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    rating = Column(Integer, nullable=False)
    review = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True),server_default=func.now())
    booking = relationship("Booking",back_populates="reviews")
    provider = relationship("User",back_populates="reviews")

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    title = Column(String(100), nullable=False)
    message = Column(String(500), nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True),server_default=func.now())
    user = relationship("User",back_populates="notifications")