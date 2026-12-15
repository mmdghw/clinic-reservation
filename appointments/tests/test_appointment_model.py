
from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import TestCase

from doctors.models import Doctor
from appointments.models import Appointment


User = get_user_model()


class AppointmentModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='model_test_user',
            password='SecurePass123!'
        )

        self.doctor = Doctor.objects.create(
            first_name='علی',
            last_name='رضایی',
            specialty='عمومی',
            is_active=True
        )

    def test_create_appointment(self):
        appointment = Appointment.objects.create(
            user=self.user,
            doctor=self.doctor,
            date=date(2027, 1, 10),
            start_time=time(10, 0),
            end_time=time(11, 0)
        )

        self.assertEqual(appointment.user, self.user)
        self.assertEqual(appointment.doctor, self.doctor)
        self.assertEqual(appointment.status, Appointment.Status.PENDING)
        self.assertFalse(appointment.reminder_sent)

    def test_appointment_string_representation(self):
        appointment = Appointment.objects.create(
            user=self.user,
            doctor=self.doctor,
            date=date(2027, 1, 10),
            start_time=time(10, 0),
            end_time=time(11, 0)
        )

        self.assertEqual(
            str(appointment),
            f'{self.user} - {self.doctor} - {appointment.date}'
        )

    def test_appointment_status_choices(self):
        self.assertEqual(
            Appointment.Status.choices,
            [
                ('PENDING', 'در انتظار تأیید'),
                ('CONFIRMED', 'تأیید شده'),
                ('CANCELLED', 'لغو شده'),
                ('COMPLETED', 'انجام شده'),
            ]
        )
