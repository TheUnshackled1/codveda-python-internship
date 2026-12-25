from django.contrib.auth import get_user_model
from django.test import TestCase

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
