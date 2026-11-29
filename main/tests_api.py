from unittest import mock

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from WiseFit.api import AuthRateThrottle
from worth_to_buy_analyzer.roles import ANALYZER_GROUP

User = get_user_model()
FAST_HASH = override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])


@FAST_HASH
class AuthApiTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.register = reverse("auth_api:register")
        self.login = reverse("auth_api:login")
        self.logout = reverse("auth_api:logout")
        self.me = reverse("auth_api:me")

    def signup(self, **overrides):
        data = {"username": "zidan", "password": "kata-sandi-kuat-91", "password_confirm": "kata-sandi-kuat-91"}
        return self.client.post(self.register, {**data, **overrides}, format="json")

    # ----- register -----
    def test_register_returns_token_and_user(self):
        resp = self.signup()
        self.assertEqual(resp.status_code, 201)
        body = resp.json()
        self.assertEqual(body["token"], Token.objects.get(user__username="zidan").key)
        self.assertEqual((body["user"]["username"], body["user"]["role"]), ("zidan", "user"))
        self.assertNotIn("password", resp.content.decode())

    def test_register_rejects_bad_input(self):
        self.assertIn("password_confirm", self.signup(password_confirm="beda").json()["errors"])
        self.assertIn("password", self.signup(password="12345678", password_confirm="12345678").json()["errors"])
        self.signup()
        duplicate = self.signup()
        self.assertEqual(duplicate.status_code, 400)
        self.assertIn("username", duplicate.json()["errors"])
        self.assertEqual(User.objects.count(), 1)

    # ----- login -----
    def test_login_returns_same_token_each_time(self):
        self.signup()
        first = self.client.post(self.login, {"username": "zidan", "password": "kata-sandi-kuat-91"}, format="json")
        second = self.client.post(self.login, {"username": "zidan", "password": "kata-sandi-kuat-91"}, format="json")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json()["token"], second.json()["token"])

    def test_login_with_wrong_password_is_401(self):
        self.signup()
        resp = self.client.post(self.login, {"username": "zidan", "password": "salah"}, format="json")
        self.assertEqual(resp.status_code, 401)
        self.assertEqual(resp.json()["message"], "Username atau password salah.")

    def test_login_is_rate_limited(self):
        self.signup()
        cache.clear()
        with mock.patch.object(AuthRateThrottle, "THROTTLE_RATES", {"auth": "3/min"}):
            codes = [
                self.client.post(self.login, {"username": "zidan", "password": "salah"}, format="json")
                for _ in range(4)
            ]
        self.assertEqual([r.status_code for r in codes], [401, 401, 401, 429])
        self.assertEqual(codes[-1].json()["code"], "throttled")
        self.assertIn("Retry-After", codes[-1])

    # ----- me dan logout -----
    def test_me_requires_token(self):
        self.assertEqual(self.client.get(self.me).status_code, 401)

    def test_me_reports_role(self):
        analyst = User.objects.create_user("sari", password="pw")
        analyst.groups.add(Group.objects.get_or_create(name=ANALYZER_GROUP)[0])
        admin = User.objects.create_superuser("root", password="pw")
        regular = User.objects.create_user("budi", password="pw")
        expected = {analyst: ("analyzer", True), admin: ("superuser", True), regular: ("user", False)}
        for user, (role, can_open) in expected.items():
            self.client.force_authenticate(user)
            body = self.client.get(self.me).json()
            self.assertEqual((body["role"], body["can_open_analyzer"]), (role, can_open), user.username)

    def test_logout_invalidates_token(self):
        token = self.signup().json()["token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(self.client.get(self.me).status_code, 200)
        self.assertEqual(self.client.post(self.logout).status_code, 204)
        self.assertEqual(self.client.get(self.me).status_code, 401)
        self.assertFalse(Token.objects.exists())


class DocsTests(TestCase):
    def test_schema_and_ui_are_public(self):
        for name in ("schema", "swagger-ui", "redoc"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_schema_lists_main_endpoints(self):
        schema = self.client.get(reverse("schema"), {"format": "json"}).json()
        for path in ("/api/auth/login/", "/api/carbon/estimates/", "/api/carbon/analyzer/factors/"):
            self.assertIn(path, schema["paths"])
        self.assertIn("tokenAuth", schema["components"]["securitySchemes"])