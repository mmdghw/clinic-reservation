
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from rest_framework.test import APIClient

from doctors.models import Doctor
from appointments.models import Appointment


User = get_user_model()


class AppointmentOwnershipTest(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            username='owner_user',
            password='SecurePass123!'
        )

        self.user2 = User.objects.create_user(
            username='other_user',
            password='SecurePass123!'
        )

        self.doctor = Doctor.objects.create(
            first_name='علی',
            last_name='رضایی',
            specialty='عمومی',
            is_active=True
        )

        appointment_date = timezone.localdate() + timedelta(days=7)

        self.appointment = Appointment.objects.create(
            user=self.user1,
            doctor=self.doctor,
            date=appointment_date,
            start_time='10:00',
            end_time='11:00',
            status=Appointment.Status.PENDING
        )

        self.client = APIClient()

    def test_user_cannot_cancel_another_users_appointment(self):
        self.client.force_authenticate(user=self.user2)

        response = self.client.patch(
            f'/api/appointments/{self.appointment.id}/cancel/',
            {},
            format='json'
        )

        self.assertEqual(response.status_code, 404)

        self.appointment.refresh_from_db()

        self.assertEqual(
            self.appointment.status,
            Appointment.Status.PENDING
        )

    def test_user_can_cancel_own_appointment(self):
        self.client.force_authenticate(user=self.user1)

        with patch('appointments.views.send_appointment_email'):
            response = self.client.patch(
                f'/api/appointments/{self.appointment.id}/cancel/',
                {},
                format='json'
            )

        self.assertEqual(response.status_code, 200)

        self.appointment.refresh_from_db()

        self.assertEqual(
            self.appointment.status,
            Appointment.Status.CANCELLED
        )
