
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

User = get_user_model()


class APIPermissionsSecurityTest(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.normal_user = User.objects.create_user(
            username='normal_security_user',
            password='SecurePass123!',
            role='USER'
        )

        self.admin_user = User.objects.create_user(
            username='admin_security_user',
            password='SecurePass123!',
            role='ADMIN'
        )

        self.admin_urls = [
            '/api/doctors/admin/doctors/',
            '/api/doctors/admin/schedules/',
            '/api/appointments/all/',
        ]

    def test_anonymous_users_cannot_access_admin_apis(self):
        for url in self.admin_urls:
            with self.subTest(url=url):
                self.client.force_authenticate(user=None)
                response = self.client.get(url)
                self.assertEqual(response.status_code, 401)

    def test_normal_users_cannot_access_admin_apis(self):
        self.client.force_authenticate(user=self.normal_user)

        for url in self.admin_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 403)

    def test_admin_users_can_access_admin_apis(self):
        self.client.force_authenticate(user=self.admin_user)

        for url in self.admin_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_registration_cannot_create_admin_user(self):
        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'fake_admin_user',
                'password': 'StrongRandomPass!927',
                'role': 'ADMIN',
            },
            format='json'
        )

        self.assertEqual(response.status_code, 201)

        created_user = User.objects.get(username='fake_admin_user')

        self.assertEqual(created_user.role, 'USER')
