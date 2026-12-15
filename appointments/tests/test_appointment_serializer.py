
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from appointments.models import Appointment
from appointments.serializers import (
    AppointmentSerializer,
    AppointmentStatusSerializer,
)
from doctors.models import Doctor, DoctorSchedule


User = get_user_model()


class AppointmentSerializerTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='serializer_user',
            password='SecurePass123!'
        )

        self.doctor = Doctor.objects.create(
            first_name='علی',
            last_name='رضایی',
            specialty='عمومی',
            is_active=True
        )

        self.appointment_date = (
            timezone.localdate() + timedelta(days=7)
        )

        DoctorSchedule.objects.create(
            doctor=self.doctor,
            weekday=self.appointment_date.weekday(),
            start_time='08:00',
            end_time='16:00',
            capacity=2,
            is_active=True
        )

    def get_data(self, **overrides):
        data = {
            'doctor': self.doctor.id,
            'date': self.appointment_date,
            'start_time': '10:00',
        }
        data.update(overrides)
        return data

    def test_valid_appointment_data(self):
        serializer = AppointmentSerializer(
            data=self.get_data()
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors
        )

    def test_past_date_is_rejected(self):
        serializer = AppointmentSerializer(
            data=self.get_data(
                date=timezone.localdate() - timedelta(days=1)
            )
        )

        self.assertFalse(serializer.is_valid())

    def test_inactive_doctor_is_rejected(self):
        self.doctor.is_active = False
        self.doctor.save()

        serializer = AppointmentSerializer(
            data=self.get_data()
        )

        self.assertFalse(serializer.is_valid())

    def test_outside_schedule_is_rejected(self):
        serializer = AppointmentSerializer(
            data=self.get_data(start_time='17:00')
        )

        self.assertFalse(serializer.is_valid())

    def test_full_capacity_is_rejected(self):
        for index in range(2):
            Appointment.objects.create(
                user=User.objects.create_user(
                    username=f'booked_user_{index}',
                    password='SecurePass123!'
                ),
                doctor=self.doctor,
                date=self.appointment_date,
                start_time='10:00',
                end_time='11:00',
                status=Appointment.Status.CONFIRMED
            )

        serializer = AppointmentSerializer(
            data=self.get_data()
        )

        self.assertFalse(serializer.is_valid())


class AppointmentStatusSerializerTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='status_user',
            password='SecurePass123!'
        )

        self.doctor = Doctor.objects.create(
            first_name='علی',
            last_name='رضایی',
            specialty='عمومی'
        )

        self.appointment = Appointment.objects.create(
            user=self.user,
            doctor=self.doctor,
            date=timezone.localdate() + timedelta(days=7),
            start_time='10:00',
            end_time='11:00',
            status=Appointment.Status.PENDING
        )

    def test_pending_can_be_confirmed(self):
        serializer = AppointmentStatusSerializer(
            instance=self.appointment,
            data={'status': Appointment.Status.CONFIRMED}
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors
        )

    def test_pending_cannot_be_completed_directly(self):
        serializer = AppointmentStatusSerializer(
            instance=self.appointment,
            data={'status': Appointment.Status.COMPLETED}
        )

        self.assertFalse(serializer.is_valid())

    def test_cancelled_appointment_cannot_be_confirmed(self):
        self.appointment.status = Appointment.Status.CANCELLED

        serializer = AppointmentStatusSerializer(
            instance=self.appointment,
            data={'status': Appointment.Status.CONFIRMED}
        )

        self.assertFalse(serializer.is_valid())
