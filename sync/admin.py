from django.contrib import admin
from .models import SyncBatch


@admin.register(SyncBatch)
class SyncBatchAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "device_id",
        "farmers_received",
        "plots_received",
        "reports_received",
        "created_at",
    )
    list_filter = ("created_at", "device_id")
    search_fields = ("device_id", "user__username")