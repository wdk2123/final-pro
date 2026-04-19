from django.conf import settings
from django.db import models


class SyncBatch(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sync_batches",
    )
    device_id = models.CharField(max_length=120, blank=True, null=True)

    farmers_received = models.PositiveIntegerField(default=0)
    plots_received = models.PositiveIntegerField(default=0)
    reports_received = models.PositiveIntegerField(default=0)

    farmers_created = models.PositiveIntegerField(default=0)
    farmers_updated = models.PositiveIntegerField(default=0)
    farmers_skipped_conflict = models.PositiveIntegerField(default=0)
    farmers_failed = models.PositiveIntegerField(default=0)

    plots_created = models.PositiveIntegerField(default=0)
    plots_updated = models.PositiveIntegerField(default=0)
    plots_skipped_conflict = models.PositiveIntegerField(default=0)
    plots_failed = models.PositiveIntegerField(default=0)

    reports_created = models.PositiveIntegerField(default=0)
    reports_updated = models.PositiveIntegerField(default=0)
    reports_skipped_conflict = models.PositiveIntegerField(default=0)
    reports_failed = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"SyncBatch#{self.id} user={self.user_id} device={self.device_id}"