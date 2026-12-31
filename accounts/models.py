"""User role profile extending Django's built-in auth.User."""

from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    ROLE_USER = "USER"
    ROLE_ADMIN = "ADMIN"
    ROLE_CHOICES = [
        (ROLE_USER, "User (Reporting)"),
        (ROLE_ADMIN, "Admin (Reviewer & Config)"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=16, choices=ROLE_CHOICES, default=ROLE_USER)

    def __str__(self) -> str:
        return f"{self.user.username} ({self.role})"


def is_portal_admin(user: User) -> bool:
    """Return True if the authenticated user has ADMIN role or is Django staff/superuser."""
    if not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    profile = getattr(user, "profile", None)
    return bool(profile and profile.role == UserProfile.ROLE_ADMIN)
