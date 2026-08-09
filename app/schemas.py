from pydantic import BaseModel, EmailStr
from datetime import datetime,date,time

class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    role: str = "Customer"
    
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    profile_image: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True

class ServiceCreate(BaseModel):
    service_name: str
    description: str
    category: str
    duration: int
    price: float


class ServiceResponse(BaseModel):
    id: int
    service_name: str
    description: str
    category: str
    duration: int
    price: float
    status: bool

    class Config:
        from_attributes = True

class AppointmentCreate(BaseModel):
    appointment_date: date
    appointment_time: time
    customer_id: int
    service_id: int

class AppointmentResponse(BaseModel):
    id: int
    appointment_date: date
    appointment_time: time
    status: str
    customer_id: int
    service_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class AvailabilityCreate(BaseModel):
    available_date: date
    start_time: time
    end_time: time
    slot_duration: int

class AvailabilityResponse(BaseModel):
    id: int
    provider_id: int
    available_date: date
    start_time: time
    end_time: time
    slot_duration: int
    status: bool
    created_at: datetime

    class Config:
        from_attributes = True

class BookingCreate(BaseModel):
    service_id: int
    appointment_date: date
    start_time: time
    end_time: time
    total_amount: float

class BookingResponse(BaseModel):
    id: int
    customer_id: int
    service_id: int
    provider_id: int
    appointment_date: date
    start_time: time
    end_time: time
    total_amount: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class BookingReschedule(BaseModel):
    appointment_date: date
    start_time: time
    end_time: time

class PaymentCreate(BaseModel):
    booking_id: int
    amount: float
    payment_method: str

class PaymentResponse(BaseModel):
    id: int
    booking_id: int
    amount: float
    payment_method: str
    payment_status: str
    payment_date: datetime
    class Config:
        from_attributes = True

class ReviewCreate(BaseModel):
    booking_id: int
    rating: int
    review: str

class ReviewResponse(BaseModel):
    id: int
    booking_id: int
    provider_id: int
    rating: int
    review: str
    created_at: datetime
    class Config:
        from_attributes = True

class NotificationCreate(BaseModel):
    title: str
    message: str

class NotificationResponse(BaseModel):
    id: int
    user_id: int
    title: str
    message: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True

class AdminDashboard(BaseModel):
    total_customers: int
    total_service_providers: int
    total_services: int
    total_bookings: int
    completed_bookings: int
    cancelled_bookings: int
    total_revenue: float

class ProviderDashboard(BaseModel):
    today_appointments: int
    upcoming_appointments: int
    completed_appointments: int
    total_earnings: float
    average_rating: float

class UserUpdate(BaseModel):
    full_name: str
    email: EmailStr

class ChangePassword(BaseModel):
    old_password: str
    new_password: str