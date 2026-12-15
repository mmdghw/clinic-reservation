
from django.db import models
from django.conf import settings
from doctors.models import Doctor


class Appointment(models.Model):

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'در انتظار تأیید'
        CONFIRMED = 'CONFIRMED', 'تأیید شده'
        CANCELLED = 'CANCELLED', 'لغو شده'
        COMPLETED = 'COMPLETED', 'انجام شده'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name='کاربر'
    )

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name='پزشک'
    )

    date = models.DateField(
        verbose_name='تاریخ نوبت'
    )

    start_time = models.TimeField(
        verbose_name='ساعت شروع'
    )

    end_time = models.TimeField(
        verbose_name='ساعت پایان'
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name='وضعیت نوبت'
    )

    reminder_sent = models.BooleanField(
        default=False,
        verbose_name='ارسال یادآوری'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت'
    )

    def __str__(self):
        return f'{self.user} - {self.doctor} - {self.date}'
