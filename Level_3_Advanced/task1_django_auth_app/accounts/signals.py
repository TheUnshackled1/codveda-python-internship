from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile(sender, instance, created, **kwargs) -> None:
    if created:
        default_role = (
            Profile.Role.ADMIN
            if (instance.is_superuser or instance.is_staff)
            else Profile.Role.USER
        )
        Profile.objects.create(user=instance, role=default_role)
