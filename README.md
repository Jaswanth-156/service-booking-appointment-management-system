# Service Booking & Appointment Management System

A REST API backend for managing services, provider availability, customer bookings, payments, reviews, notifications, and dashboards.

## Technologies Used

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Pydantic
- JWT Authentication
- Alembic
- Uvicorn
- Passlib
- python-jose

## Features

### Authentication

- User registration
- User login
- JWT authentication
- Role-based access control
- Profile management
- Change password
- Profile image upload

### Service Management

- Create service
- View services
- View service by ID
- Update service
- Delete service
- Service categories
- Service pricing

### Provider Availability

- Create availability
- View availability
- Update availability
- Delete availability
- Prevent overlapping time slots

### Booking Management

- Create booking
- View bookings
- Confirm booking
- Reject booking
- Cancel booking
- Complete booking
- Reschedule booking
- Booking history

### Payments

- Create payment
- View payment
- Refund payment
- Payment status tracking

### Reviews

- Create review
- Update review
- Delete review
- View provider reviews
- Calculate average rating

### Notifications

- Booking created notification
- Booking confirmed notification
- Booking cancelled notification
- Booking rescheduled notification
- Mark notification as read
- Background task for appointment reminder processing

### Dashboards

- Admin dashboard
- Provider dashboard

## Project Structure

```text
service_booking_system/
│
├── app/
│   ├── dependencies/
│   ├── repositories/
│   ├── routers/
│   ├── services/
│   ├── uploads/
│   ├── utils/
│   ├── auth.py
│   ├── background_tasks.py
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
│
├── alembic/
│   └── versions/
│
├── .env
├── .env.example
├── .gitignore
├── alembic.ini
└── README.md
```
