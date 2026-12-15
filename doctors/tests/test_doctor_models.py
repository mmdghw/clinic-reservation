
from datetime import time

from django.core.exceptions import ValidationError
from django.test import TestCase

from doctors.models import Doctor, DoctorSchedule


class DoctorModelTest(TestCase):

    def setUp(self):
        self.doctor = Doctor.objects.create(
            first_name='علی',
            last_name='رضایی',
            specialty='قلب',
            phone='09123456789',
            description='متخصص قلب و عروق'
        )

    def test_create_doctor(self):
        self.assertEqual(self.doctor.first_name, 'علی')
        self.assertEqual(self.doctor.last_name, 'رضایی')
        self.assertEqual(self.doctor.specialty, 'قلب')
        self.assertTrue(self.doctor.is_active)

    def test_doctor_string_representation(self):
        self.assertEqual(str(self.doctor), 'علی رضایی')

    def test_doctor_default_active(self):
        self.assertTrue(self.doctor.is_active)


class DoctorScheduleModelTest(TestCase):

    def setUp(self):
        self.doctor = Doctor.objects.create(
            first_name='علی',
            last_name='رضایی',
            specialty='قلب'
        )

    def test_create_schedule(self):
        schedule = DoctorSchedule.objects.create(
            doctor=self.doctor,
            weekday=0,
            start_time=time(8, 0),
            end_time=time(16, 0),
            capacity=3
        )

        self.assertEqual(schedule.doctor, self.doctor)
        self.assertEqual(schedule.weekday, 0)
        self.assertEqual(schedule.capacity, 3)
        self.assertTrue(schedule.is_active)

    def test_schedule_default_capacity(self):
        schedule = DoctorSchedule.objects.create(
            doctor=self.doctor,
            weekday=1,
            start_time=time(8, 0),
            end_time=time(16, 0)
        )

        self.assertEqual(schedule.capacity, 1)

    def test_schedule_string_representation(self):
        schedule = DoctorSchedule.objects.create(
            doctor=self.doctor,
            weekday=0,
            start_time=time(8, 0),
            end_time=time(16, 0)
        )

        self.assertEqual(
            str(schedule),
            'علی رضایی - دوشنبه'
        )

    def test_schedule_minimum_capacity(self):
        schedule = DoctorSchedule(
            doctor=self.doctor,
            weekday=0,
            start_time=time(8, 0),
            end_time=time(16, 0),
            capacity=0
        )

        with self.assertRaises(ValidationError):
            schedule.full_clean()
