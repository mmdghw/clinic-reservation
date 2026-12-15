
import queue
import threading
from datetime import time, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import connection, close_old_connections, connections
from django.test import TransactionTestCase
from django.utils import timezone

from rest_framework.test import APIClient

from doctors.models import Doctor, DoctorSchedule
from appointments.models import Appointment


class AppointmentRaceConditionTest(TransactionTestCase):

    reset_sequences = True

    def setUp(self):

        if connection.vendor != 'postgresql':
            self.skipTest(
                'این تست باید روی PostgreSQL اجرا شود.'
            )

        User = get_user_model()

        self.user1 = User.objects.create_user(
            username='race_user_1',
            password='Test123456',
        )

        self.user2 = User.objects.create_user(
            username='race_user_2',
            password='Test123456',
        )

        self.doctor = Doctor.objects.create(
            first_name='علی',
            last_name='رضایی',
            specialty='عمومی',
            is_active=True,
        )

        self.appointment_date = (
            timezone.localdate() + timedelta(days=7)
        )

        DoctorSchedule.objects.create(
            doctor=self.doctor,
            weekday=self.appointment_date.weekday(),
            start_time=time(9, 0),
            end_time=time(12, 0),
            capacity=1,
            is_active=True,
        )

    @patch('appointments.views.send_appointment_email')
    def test_two_users_cannot_book_last_capacity_simultaneously(
        self,
        mock_email
    ):

        barrier = threading.Barrier(2)
        results = queue.Queue()

        def make_booking(user):

            close_old_connections()

            try:

                client = APIClient()
                client.force_authenticate(user=user)

                barrier.wait(timeout=15)

                response = client.post(
                    '/api/appointments/',
                    {
                        'doctor': self.doctor.id,
                        'date': self.appointment_date.isoformat(),
                        'start_time': '10:00',
                    },
                    format='json',
                )

                results.put(response.status_code)

            except Exception as error:
                results.put(error)

            finally:
                connections.close_all()

        threads = [
            threading.Thread(
                target=make_booking,
                args=(self.user1,)
            ),
            threading.Thread(
                target=make_booking,
                args=(self.user2,)
            ),
        ]

        for thread in threads:
            thread.start()

        for thread in threads:
            thread.join(timeout=30)

        for thread in threads:
            self.assertFalse(
                thread.is_alive(),
                'درخواست رزرو بیش از حد منتظر ماند.'
            )

        responses = [
            results.get(timeout=5),
            results.get(timeout=5),
        ]

        errors = [
            result for result in responses
            if isinstance(result, Exception)
        ]

        self.assertEqual(
            errors,
            [],
            f'خطا در درخواست هم‌زمان: {errors}'
        )

        self.assertCountEqual(
            responses,
            [201, 400],
        )

        booked_count = Appointment.objects.filter(
            doctor=self.doctor,
            date=self.appointment_date,
            start_time=time(10, 0),
            status__in=[
                Appointment.Status.PENDING,
                Appointment.Status.CONFIRMED,
            ],
        ).count()

        self.assertEqual(booked_count, 1)
