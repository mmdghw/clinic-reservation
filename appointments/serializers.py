
from datetime import datetime, timedelta

from django.utils import timezone

from rest_framework import serializers

from .models import Appointment
from doctors.models import DoctorSchedule


class AppointmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Appointment
        fields = '__all__'
        read_only_fields = (
            'user',
            'status',
            'end_time',
            'created_at',
            'reminder_sent',
        )

    def validate(self, attrs):

        if self.instance:
            appointment_date = attrs.get(
                'date',
                self.instance.date
            )
            doctor = attrs.get(
                'doctor',
                self.instance.doctor
            )
            start_time = attrs.get(
                'start_time',
                self.instance.start_time
            )
        else:
            appointment_date = attrs.get('date')
            doctor = attrs.get('doctor')
            start_time = attrs.get('start_time')

        if not appointment_date or not doctor or not start_time:
            return attrs

        today = timezone.localdate()

        if appointment_date < today:
            raise serializers.ValidationError(
                'امکان رزرو نوبت در تاریخ گذشته وجود ندارد.'
            )

        if not doctor.is_active:
            raise serializers.ValidationError(
                'امکان رزرو نوبت برای پزشک غیرفعال وجود ندارد.'
            )

        if appointment_date == today:
            current_time = timezone.localtime().time().replace(
                tzinfo=None
            )

            if start_time <= current_time:
                raise serializers.ValidationError(
                    'امکان رزرو نوبت در ساعت گذشته وجود ندارد.'
                )

        start_datetime = datetime.combine(
            appointment_date,
            start_time
        )

        end_datetime = start_datetime + timedelta(hours=1)

        if end_datetime.date() != appointment_date:
            raise serializers.ValidationError(
                'ساعت پایان نوبت نباید وارد روز بعد شود.'
            )

        schedules = DoctorSchedule.objects.filter(
            doctor=doctor,
            weekday=appointment_date.weekday(),
            is_active=True
        )

        schedule = schedules.filter(
            start_time__lte=start_time,
            end_time__gte=end_datetime.time()
        ).first()

        if not schedule:
            raise serializers.ValidationError(
                'ساعت انتخاب‌شده خارج از برنامه کاری پزشک است.'
            )

        overlapping_appointments = Appointment.objects.filter(
            doctor=doctor,
            date=appointment_date,
            status__in=[
                Appointment.Status.PENDING,
                Appointment.Status.CONFIRMED,
            ],
            start_time__lt=end_datetime.time(),
            end_time__gt=start_time,
        )

        if self.instance:
            overlapping_appointments = (
                overlapping_appointments.exclude(
                    pk=self.instance.pk
                )
            )

        booked_count = overlapping_appointments.count()

        if booked_count >= schedule.capacity:
            raise serializers.ValidationError(
                'ظرفیت نوبت در این ساعت تکمیل شده است.'
            )

        return attrs


class AppointmentStatusSerializer(serializers.ModelSerializer):

    class Meta:
        model = Appointment
        fields = ['status']

    def validate_status(self, value):

        appointment = self.instance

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

        if value == appointment.status:
            return value

        allowed = allowed_transitions.get(
            appointment.status,
            []
        )

        if value not in allowed:
            raise serializers.ValidationError(
                'تغییر وضعیت این نوبت مجاز نیست.'
            )

        return value

class AvailableSlotSerializer(serializers.Serializer):
    start_time = serializers.CharField()
    end_time = serializers.CharField()
    capacity = serializers.IntegerField()
    booked_count = serializers.IntegerField()
    remaining_capacity = serializers.IntegerField()


class AvailableSlotsResponseSerializer(serializers.Serializer):
    available_slots = AvailableSlotSerializer(many=True)
