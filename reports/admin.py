from django.contrib import admin
from .models import Crop, Report

@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("id", "plot", "crop", "season", "year", "expected_yield_kg", "created_by", "created_at")
    list_filter = ("season", "year", "crop", "created_at")