from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        SUPERVISOR = "SUPERVISOR", "Supervisor"
        ENUMERATOR = "ENUMERATOR", "Enumerator"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.ENUMERATOR,
    )

    phone = models.CharField(max_length=20, blank=True, null=True)