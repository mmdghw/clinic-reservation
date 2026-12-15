
from django.contrib import admin
from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Appointment
from notifications.services import send_appointment_email


class AppointmentAdminForm(forms.ModelForm):

    class Meta:
        model = Appointment
        fields = '__all__'

    def clean(self):
        cleaned_data = super().clean()

        new_status = cleaned_data.get('status')

        if not self.instance.pk or not new_status:
            return cleaned_data

        old_appointment = Appointment.objects.get(
            pk=self.instance.pk
        )

        old_status = old_appointment.status

        allowed_transitions = {
            Appointment.Status.PENDING: [
                Appointment.Status.CONFIRMED,
                Appointment.Status.CANCELLED,
            ],
            Appointment.Status.CONFIRMED: [
                Appointment.Status.CANCELLED,
                Appointment.Status.COMPLETED,
            ],
            Appointment.Status.CANCELLED: [],
            Appointment.Status.COMPLETED: [],
        }

        if new_status == old_status:
            return cleaned_data

        allowed = allowed_transitions.get(old_status, [])

        if new_status not in allowed:
            raise ValidationError(
                'تغییر وضعیت این نوبت مجاز نیست.'
            )

        return cleaned_data


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):

    form = AppointmentAdminForm

    list_display = (
        'user',
        'doctor',
        'date',
        'start_time',
        'end_time',
        'status',
    )

    list_filter = (
        'status',
        'date',
        'doctor',
    )

    search_fields = (
        'user__username',
        'doctor__first_name',
        'doctor__last_name',
    )

    def save_model(self, request, obj, form, change):

        old_status = None

        if change:
            old_status = Appointment.objects.get(
                pk=obj.pk
            ).status

        super().save_model(request, obj, form, change)

        if old_status != obj.status:

            status_messages = {
                Appointment.Status.CONFIRMED: (
                    'تأیید نوبت',
                    'نوبت شما توسط مدیر سامانه تأیید شد.'
                ),
                Appointment.Status.CANCELLED: (
                    'لغو نوبت',
                    'نوبت شما توسط مدیر سامانه لغو شد.'
                ),
                Appointment.Status.COMPLETED: (
                    'اتمام نوبت',
                    'وضعیت نوبت شما به انجام‌شده تغییر کرد.'
                ),
            }

            email_data = status_messages.get(obj.status)

            if email_data:
                subject, message = email_data

                transaction.on_commit(
                    lambda: send_appointment_email(
                        obj,
                        subject,
                        (
                            f'سلام {obj.user.username} عزیز\n\n'
                            f'{message}\n'
                            f'پزشک: {obj.doctor}\n'
                            f'تاریخ: {obj.date}\n'
                            f'ساعت: {obj.start_time}'
                        )
                    )
                )
