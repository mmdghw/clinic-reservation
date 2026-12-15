
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from doctors.models import Doctor
from appointments.models import Appointment


class PatientManagementTests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username='test_admin',
            password='AdminPass123!',
            role=User.Role.ADMIN
        )

        self.patient = User.objects.create_user(
            username='test_patient',
            password='PatientPass123!',
            first_name='Mohammad',
            last_name='Test',
            phone='09123456789',
            role=User.Role.USER
        )

        self.doctor = Doctor.objects.create(
            first_name='Ali',
            last_name='Ahmadi',
            specialty='General',
            phone='09111111111',
            description='Test doctor',
            is_active=True
        )

        self.list_url = '/api/accounts/admin/patients/'

    def authenticate(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}'
        )

    def test_admin_can_list_patients(self):
        self.authenticate(self.admin)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertNotIn('password', response.data[0])

    def test_normal_user_cannot_list_patients(self):
        self.authenticate(self.patient)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patient_search(self):
        self.authenticate(self.admin)

        response = self.client.get(
            self.list_url,
            {'search': 'Mohammad'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_admin_can_view_patient_details_and_appointments(self):
        Appointment.objects.create(
            user=self.patient,
            doctor=self.doctor,
            date='2027-01-10',
            start_time='10:00',
            end_time='11:00'
        )

        self.authenticate(self.admin)

        response = self.client.get(
            f'{self.list_url}{self.patient.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['appointments']), 1)
        self.assertNotIn('password', response.data)

    def test_admin_can_deactivate_patient(self):
        self.authenticate(self.admin)

        response = self.client.patch(
            f'{self.list_url}{self.patient.id}/activation/',
            {'is_active': False},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.patient.refresh_from_db()
        self.assertFalse(self.patient.is_active)

    def test_admin_can_reactivate_patient(self):
        self.patient.is_active = False
        self.patient.save()

        self.authenticate(self.admin)

        response = self.client.patch(
            f'{self.list_url}{self.patient.id}/activation/',
            {'is_active': True},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.patient.refresh_from_db()
        self.assertTrue(self.patient.is_active)

    def test_admin_account_cannot_be_deactivated_as_patient(self):
        self.authenticate(self.admin)

        response = self.client.patch(
            f'{self.list_url}{self.admin.id}/activation/',
            {'is_active': False},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

    def test_invalid_activation_value(self):
        self.authenticate(self.admin)

        response = self.client.patch(
            f'{self.list_url}{self.patient.id}/activation/',
            {'is_active': 'false'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    def test_deactivated_patient_cannot_use_old_access_token(self):
        self.authenticate(self.patient)

        old_token = self.client._credentials['HTTP_AUTHORIZATION']

        self.patient.is_active = False
        self.patient.save(update_fields=['is_active'])

        self.client.credentials(
            HTTP_AUTHORIZATION=old_token
        )

        response = self.client.get('/api/accounts/profile/')

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_deactivated_patient_cannot_obtain_new_token(self):
        response = self.client.post(
            '/api/accounts/login/',
            {
                'username': 'test_patient',
                'password': 'PatientPass123!'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.patient.is_active = False
        self.patient.save(update_fields=['is_active'])

        response = self.client.post(
            '/api/accounts/login/',
            {
                'username': 'test_patient',
                'password': 'PatientPass123!'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_deactivating_patient_preserves_appointments(self):
        appointment = Appointment.objects.create(
            user=self.patient,
            doctor=self.doctor,
            date='2027-01-10',
            start_time='10:00',
            end_time='11:00'
        )

        self.authenticate(self.admin)

        response = self.client.patch(
            f'{self.list_url}{self.patient.id}/activation/',
            {'is_active': False},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertTrue(
            Appointment.objects.filter(
                id=appointment.id,
                user=self.patient
            ).exists()
        ) 