from rest_framework import serializers
from .models import Farmer, Plot

class FarmerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Farmer
        fields = "__all__"
        read_only_fields = ("id", "created_by", "created_at", "updated_at")


class PlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plot
        fields = "__all__"
        read_only_fields = ("id", "created_by", "created_at", "updated_at")