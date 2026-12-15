
from django.core.mail import send_mail
from django.conf import settings


def send_appointment_email(appointment, subject, message):
    user_email = appointment.user.email

    if not user_email:
        return False

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user_email],
        fail_silently=False,
    )

    return True
