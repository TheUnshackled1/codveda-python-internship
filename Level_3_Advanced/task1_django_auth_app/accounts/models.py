from django.conf import settings
from django.db import models


class Profile(models.Model):
    class Role(models.TextChoices):
        USER = "user", "Regular User"
        ADMIN = "admin", "Admin"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.USER,
    )

    @property
    def is_admin(self) -> bool:
        return self.role == self.Role.ADMIN or self.user.is_staff or self.user.is_superuser

    def __str__(self) -> str:
        return f"{self.user.username} ({self.get_role_display()})"


def is_admin_user(user) -> bool:
    if not getattr(user, "is_authenticated", False):
        return False
    if user.is_superuser or user.is_staff:
        return True
    profile = getattr(user, "profile", None)
    return bool(profile and profile.role == Profile.Role.ADMIN)
