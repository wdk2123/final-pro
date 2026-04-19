import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class Farmer(models.Model):
    # Sync fields
    external_id = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True)
    client_updated_at = models.DateTimeField(default=timezone.now)

    # Main fields
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True, null=True)

    region = models.CharField(max_length=80, blank=True, null=True)
    zone = models.CharField(max_length=80, blank=True, null=True)
    woreda = models.CharField(max_length=80, blank=True, null=True)
    kebele = models.CharField(max_length=80, blank=True, null=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="farmers",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["created_by"]),
            models.Index(fields=["region", "zone", "woreda"]),
        ]

    def __str__(self):
        return self.full_name


class Plot(models.Model):
    # Sync fields
    external_id = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True)
    client_updated_at = models.DateTimeField(default=timezone.now)

    farmer = models.ForeignKey(
        "farmers.Farmer",
        on_delete=models.CASCADE,
        related_name="plots",
    )

    name = models.CharField(max_length=120, blank=True, null=True)
    area_ha = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    location_accuracy_m = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="plots",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["farmer"]),
            models.Index(fields=["created_by"]),
        ]

    def __str__(self):
        return self.name or f"Plot #{self.id} ({self.farmer.full_name})"