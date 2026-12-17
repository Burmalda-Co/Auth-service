from django.urls import reverse
from rest_framework.test import APITestCase

from .models import User

PAYLOAD = {
    "username": "alice",
    "email": "alice@example.com",
    "password": "StrongPass123!",
    "password2": "StrongPass123!",
}


class AuthFlowTests(APITestCase):
    def test_register(self):
        r = self.client.post(reverse("register"), PAYLOAD)
        self.assertEqual(r.status_code, 201)
        self.assertIn("access", r.data)
        self.assertIn("refresh", r.data)
        self.assertNotIn("password", r.data["user"])
        self.assertTrue(User.objects.filter(username="alice").exists())

    def test_register_password_mismatch(self):
        r = self.client.post(reverse("register"), {**PAYLOAD, "password2": "x"})
        self.assertEqual(r.status_code, 400)

    def test_register_weak_password(self):
        r = self.client.post(reverse("register"), {**PAYLOAD, "password": "123", "password2": "123"})
        self.assertEqual(r.status_code, 400)

    def test_register_duplicate_email(self):
        self.client.post(reverse("register"), PAYLOAD)
        r = self.client.post(reverse("register"), {**PAYLOAD, "username": "bob", "email": "ALICE@example.com"})
        self.assertEqual(r.status_code, 400)

    def test_login(self):
        User.objects.create_user("alice", "alice@example.com", "StrongPass123!")
        r = self.client.post(reverse("login"), {"username": "alice", "password": "StrongPass123!"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["user"]["username"], "alice")

    def test_login_wrong_password(self):
        User.objects.create_user("alice", "alice@example.com", "StrongPass123!")
        r = self.client.post(reverse("login"), {"username": "alice", "password": "bad"})
        self.assertEqual(r.status_code, 401)

    def test_refresh_rotates_token(self):
        tokens = self.client.post(reverse("register"), PAYLOAD).data
        r = self.client.post(reverse("refresh"), {"refresh": tokens["refresh"]})
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)
        # the old refresh token is blacklisted after rotation
        r = self.client.post(reverse("refresh"), {"refresh": tokens["refresh"]})
        self.assertEqual(r.status_code, 401)

    def test_logout_blacklists_refresh(self):
        tokens = self.client.post(reverse("register"), PAYLOAD).data
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        r = self.client.post(reverse("logout"), {"refresh": tokens["refresh"]})
        self.assertEqual(r.status_code, 204)
        self.client.credentials()
        r = self.client.post(reverse("refresh"), {"refresh": tokens["refresh"]})
        self.assertEqual(r.status_code, 401)

    def test_logout_requires_auth(self):
        r = self.client.post(reverse("logout"), {"refresh": "x"})
        self.assertEqual(r.status_code, 401)

    def test_logout_invalid_token(self):
        tokens = self.client.post(reverse("register"), PAYLOAD).data
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        r = self.client.post(reverse("logout"), {"refresh": "garbage"})
        self.assertEqual(r.status_code, 400)


class DocsTests(APITestCase):
    def test_schema_and_ui(self):
        r = self.client.get(reverse("schema"))
        self.assertEqual(r.status_code, 200)
        for p in ("register", "login", "refresh", "logout"):
            self.assertIn(f"/api/auth/{p}/", r.data["paths"])
        self.assertEqual(self.client.get(reverse("swagger-ui")).status_code, 200)
        self.assertEqual(self.client.get(reverse("redoc")).status_code, 200)
