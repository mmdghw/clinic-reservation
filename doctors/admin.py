
from django.contrib import admin
from .models import Doctor, DoctorSchedule


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):

    list_display = (
        'first_name',
        'last_name',
        'specialty',
        'phone',
        'is_active',
    )

    list_filter = ('specialty', 'is_active')

    search_fields = (
        'first_name',
        'last_name',
        'specialty',
    )


@admin.register(DoctorSchedule)
class DoctorScheduleAdmin(admin.ModelAdmin):

    list_display = (
        'doctor',
        'weekday',
        'start_time',
        'end_time',
        'capacity',
        'is_active',
    )

    list_filter = (
        'weekday',
        'is_active',
        'doctor',
    )
