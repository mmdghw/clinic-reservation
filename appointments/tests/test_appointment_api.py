
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from rest_framework.test import APIClient

from appointments.models import Appointment
from doctors.models import Doctor, DoctorSchedule


User = get_user_model()


class AppointmentAPITest(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            username='api_user1',
            password='SecurePass123!'
        )

        self.user2 = User.objects.create_user(
            username='api_user2',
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

        self.client = APIClient()

    def create_appointment(self, user, start_time='10:00'):
        return Appointment.objects.create(
            user=user,
            doctor=self.doctor,
            date=self.appointment_date,
            start_time=start_time,
            end_time='11:00',
            status=Appointment.Status.PENDING
        )

    def test_authenticated_user_can_create_appointment(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.post(
            '/api/appointments/',
            {
                'doctor': self.doctor.id,
                'date': self.appointment_date.isoformat(),
                'start_time': '10:00',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 201)

        appointment = Appointment.objects.get(
            user=self.user1
        )

        self.assertEqual(
            appointment.status,
            Appointment.Status.PENDING
        )

        self.assertEqual(
            appointment.end_time.strftime('%H:%M'),
            '11:00'
        )

    def test_anonymous_user_cannot_create_appointment(self):
        response = self.client.post(
            '/api/appointments/',
            {
                'doctor': self.doctor.id,
                'date': self.appointment_date.isoformat(),
                'start_time': '10:00',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 401)

    def test_user_can_only_see_own_appointments(self):
        self.create_appointment(self.user1)
        self.create_appointment(self.user2, '12:00')

        self.client.force_authenticate(user=self.user1)

        response = self.client.get(
            '/api/appointments/my/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['user'],
            self.user1.id
        )

    def test_user_can_cancel_own_appointment(self):
        appointment = self.create_appointment(self.user1)

        self.client.force_authenticate(user=self.user1)

        response = self.client.patch(
            f'/api/appointments/{appointment.id}/cancel/',
            {},
            format='json'
        )

        self.assertEqual(response.status_code, 200)

        appointment.refresh_from_db()

        self.assertEqual(
            appointment.status,
            Appointment.Status.CANCELLED
        )

    def test_user_cannot_cancel_another_users_appointment(self):
        appointment = self.create_appointment(self.user1)

        self.client.force_authenticate(user=self.user2)

        response = self.client.patch(
            f'/api/appointments/{appointment.id}/cancel/',
            {},
            format='json'
        )

        self.assertEqual(response.status_code, 404)

        appointment.refresh_from_db()

        self.assertEqual(
            appointment.status,
            Appointment.Status.PENDING
        )

    def test_available_slots_api(self):
        response = self.client.get(
            '/api/appointments/available-slots/',
            {
                'doctor': self.doctor.id,
                'date': self.appointment_date.isoformat()
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            'available_slots',
            response.data
        )

        self.assertTrue(
            len(response.data['available_slots']) > 0
        )
