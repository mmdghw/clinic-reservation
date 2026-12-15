
from datetime import datetime, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from appointments.models import Appointment
from notifications.services import send_appointment_email


class Command(BaseCommand):

    help = 'Send email reminders for confirmed appointments within 24 hours'

    def handle(self, *args, **options):

        now = timezone.localtime()
        deadline = now + timedelta(hours=24)

        appointments = Appointment.objects.filter(
            status=Appointment.Status.CONFIRMED,
            reminder_sent=False,
            date__gte=now.date(),
            date__lte=deadline.date(),
        ).select_related('user', 'doctor')

        email_count = 0
        no_email_count = 0
        failed_count = 0

        for appointment in appointments:

            appointment_datetime = timezone.make_aware(
                datetime.combine(
                    appointment.date,
                    appointment.start_time,
                ),
                timezone.get_current_timezone(),
            )

            if not (now < appointment_datetime <= deadline):
                continue

            if not appointment.user.email:
                no_email_count += 1
                continue

            message = (
                f'سلام {appointment.user.username} عزیز\n\n'
                'این ایمیل یادآوری نوبت پزشکی شماست.\n\n'
                f'پزشک: {appointment.doctor}\n'
                f'تاریخ: {appointment.date}\n'
                f'ساعت: {appointment.start_time}\n\n'
                'لطفاً در زمان مقرر در کلینیک حضور داشته باشید.\n'
                'با تشکر'
            )

            try:
                email_sent = send_appointment_email(
                    appointment,
                    'یادآوری نوبت کلینیک',
                    message,
                )

                if email_sent:
                    email_count += 1
                    appointment.reminder_sent = True
                    appointment.save(update_fields=['reminder_sent'])

            except Exception as error:
                failed_count += 1
                self.stderr.write(
                    f'خطا در ارسال یادآوری نوبت {appointment.id}: {error}'
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'تعداد ایمیل‌های ارسال‌شده: {email_count}'
            )
        )

        self.stdout.write(
            f'تعداد نوبت‌های بدون ایمیل: {no_email_count}'
        )

        self.stdout.write(
            f'تعداد ارسال‌های ناموفق: {failed_count}'
        )
