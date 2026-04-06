from django.test import TestCase
from django.urls import reverse
from .models import User


class UserModelTest(TestCase):
    def test_create_user(self):
        user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123",
            bio="Test bio",
        )
        self.assertEqual(user.username, "testuser")
        self.assertEqual(user.email, "test@example.com")
        self.assertTrue(user.check_password("testpass123"))
        self.assertEqual(user.bio, "Test bio")

    def test_user_str(self):
        user = User.objects.create_user(username="testuser", password="testpass123")
        self.assertEqual(str(user), "testuser")


class AuthViewTest(TestCase):
    def test_register_view_get(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/register.html")

    def test_register_view_post(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password1": "testpass123",
                "password2": "testpass123",
                "bio": "New user bio",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_login_view_get(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/login.html")

    def test_login_view_post(self):
        User.objects.create_user(username="loginuser", password="testpass123")
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "loginuser",
                "password": "testpass123",
            },
        )
        self.assertEqual(response.status_code, 302)

    def test_logout_view(self):
        user = User.objects.create_user(username="logoutuser", password="testpass123")
        self.client.login(username="logoutuser", password="testpass123")
        response = self.client.post(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 302)


class AuthAPITest(TestCase):
    def test_api_register(self):
        response = self.client.post(
            reverse("accounts:api_register"),
            {
                "username": "apiuser",
                "email": "api@example.com",
                "password": "testpass123",
                "password2": "testpass123",
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(username="apiuser").exists())

    def test_api_login(self):
        User.objects.create_user(username="apiuser", password="testpass123")
        response = self.client.post(
            reverse("accounts:api_login"),
            {
                "username": "apiuser",
                "password": "testpass123",
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)

    def test_api_login_invalid_credentials(self):
        response = self.client.post(
            reverse("accounts:api_login"),
            {
                "username": "wronguser",
                "password": "wrongpass",
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
