from django.contrib import admin
from .models import Farmer, Plot

@admin.register(Farmer)
class FarmerAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "phone", "region", "zone", "woreda", "created_by", "created_at")
    search_fields = ("full_name", "phone")
    list_filter = ("region", "zone", "woreda", "created_at")

@admin.register(Plot)
class PlotAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "farmer", "area_ha", "latitude", "longitude", "created_by", "created_at")
    search_fields = ("name", "farmer__full_name")
    list_filter = ("created_at",)