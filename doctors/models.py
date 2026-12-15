
from django.db import models
from django.core.validators import MinValueValidator


class Doctor(models.Model):

    first_name = models.CharField(
        max_length=100,
        verbose_name='نام'
    )

    last_name = models.CharField(
        max_length=100,
        verbose_name='نام خانوادگی'
    )

    specialty = models.CharField(
        max_length=100,
        verbose_name='تخصص'
    )

    phone = models.CharField(
        max_length=15,
        blank=True,
        verbose_name='شماره تماس'
    )

    description = models.TextField(
        blank=True,
        verbose_name='توضیحات'
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name='پزشک فعال'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت'
    )

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class DoctorSchedule(models.Model):

    WEEKDAYS = [
        (0, 'دوشنبه'),
        (1, 'سه‌شنبه'),
        (2, 'چهارشنبه'),
        (3, 'پنجشنبه'),
        (4, 'جمعه'),
        (5, 'شنبه'),
        (6, 'یکشنبه'),
    ]

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='schedules',
        verbose_name='پزشک'
    )

    weekday = models.PositiveSmallIntegerField(
        choices=WEEKDAYS,
        verbose_name='روز هفته'
    )

    start_time = models.TimeField(
        verbose_name='ساعت شروع'
    )

    end_time = models.TimeField(
        verbose_name='ساعت پایان'
    )

    capacity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name='ظرفیت هر ساعت'
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name='روز کاری فعال'
    )

    def __str__(self):
        return f'{self.doctor} - {self.get_weekday_display()}'
