def booking_notification(
    customer_id: int,
    service_id: int,
):
    print("=" * 50)
    print("Appointment Reminder")
    print(f"Customer ID : {customer_id}")
    print(f"Service ID  : {service_id}")
    print("Your appointment has been booked successfully.")
    print("Please arrive 10 minutes before your appointment.")
    print("=" * 50)