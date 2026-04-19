import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class Crop(models.Model):
    name = models.CharField(max_length=80, unique=True)

    def __str__(self):
        return self.name


class Report(models.Model):
    class Season(models.TextChoices):
        MEHER = "MEHER", "Meher"
        BELG = "BELG", "Belg"
        OTHER = "OTHER", "Other"

    # Sync fields
    external_id = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True)
    client_updated_at = models.DateTimeField(default=timezone.now)

    plot = models.ForeignKey(
        "farmers.Plot",
        on_delete=models.CASCADE,
        related_name="reports",
    )
    crop = models.ForeignKey(
        "reports.Crop",
        on_delete=models.PROTECT,
        related_name="reports",
    )

    season = models.CharField(max_length=10, choices=Season.choices, default=Season.MEHER)
    year = models.PositiveIntegerField()

    expected_yield_kg = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    actual_yield_kg = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    notes = models.TextField(blank=True, null=True)

    # When the report was recorded on server (not client time)
    reported_at = models.DateTimeField(auto_now_add=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reports",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["plot"]),
            models.Index(fields=["crop"]),
            models.Index(fields=["season", "year"]),
            models.Index(fields=["created_by"]),
        ]

    def __str__(self):
        return f"{self.crop.name} report ({self.season}-{self.year})"