import re

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from .models import Profile, is_admin_user

User = get_user_model()


class ProfileModelTests(TestCase):
    def test_regular_user_auto_gets_user_profile(self) -> None:
        user = User.objects.create_user(username="alice", password="Password123!")
        self.assertEqual(user.profile.role, Profile.Role.USER)
        self.assertFalse(is_admin_user(user))

    def test_superuser_auto_gets_admin_profile(self) -> None:
        admin_user = User.objects.create_superuser(
            username="boss", email="boss@example.com", password="Password123!"
        )
        self.assertEqual(admin_user.profile.role, Profile.Role.ADMIN)
        self.assertTrue(is_admin_user(admin_user))


class AuthFlowTests(TestCase):
    def test_protected_home_redirects_anonymous_user_to_login(self) -> None:
        response = self.client.get(reverse("tasks:task_list"))
        self.assertRedirects(response, f"{reverse('accounts:login')}?next=/")

    def test_register_creates_user_profile_and_logs_in(self) -> None:
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertRedirects(response, reverse("tasks:task_list"))
        user = User.objects.get(username="newuser")
        self.assertEqual(user.profile.role, Profile.Role.USER)
        self.assertTrue(int(self.client.session["_auth_user_id"]) == user.id)

    def test_login_and_logout_flow(self) -> None:
        User.objects.create_user(username="member", password="Password123!")
        login_resp = self.client.post(
            reverse("accounts:login"),
            {"username": "member", "password": "Password123!"},
        )
        self.assertRedirects(login_resp, reverse("tasks:task_list"))
        logout_resp = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(logout_resp, reverse("accounts:login"))

    def test_password_reset_email_and_confirm_flow(self) -> None:
        User.objects.create_user(
            username="resetme",
            email="resetme@example.com",
            password="OldPassword123!",
        )
        reset_resp = self.client.post(
            reverse("accounts:password_reset"),
            {"email": "resetme@example.com"},
        )
        self.assertRedirects(reset_resp, reverse("accounts:password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)

        match = re.search(r"(/accounts/reset/[^\s]+)", mail.outbox[0].body)
        self.assertIsNotNone(match)
        confirm_url = match.group(1)

        get_confirm = self.client.get(confirm_url, follow=True)
        self.assertEqual(get_confirm.status_code, 200)
        final_url = get_confirm.redirect_chain[-1][0]

        post_confirm = self.client.post(
            final_url,
            {"new_password1": "BrandNewPass123!", "new_password2": "BrandNewPass123!"},
        )
        self.assertRedirects(post_confirm, reverse("accounts:password_reset_complete"))

        self.assertTrue(
            self.client.login(username="resetme", password="BrandNewPass123!")
        )
