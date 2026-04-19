from rest_framework import serializers


class FarmerPushSerializer(serializers.Serializer):
    external_id = serializers.UUIDField()
    client_updated_at = serializers.DateTimeField()

    full_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=20, required=False, allow_null=True, allow_blank=True)

    region = serializers.CharField(max_length=80, required=False, allow_null=True, allow_blank=True)
    zone = serializers.CharField(max_length=80, required=False, allow_null=True, allow_blank=True)
    woreda = serializers.CharField(max_length=80, required=False, allow_null=True, allow_blank=True)
    kebele = serializers.CharField(max_length=80, required=False, allow_null=True, allow_blank=True)


class PlotPushSerializer(serializers.Serializer):
    external_id = serializers.UUIDField()
    client_updated_at = serializers.DateTimeField()

    farmer_external_id = serializers.UUIDField()

    name = serializers.CharField(max_length=120, required=False, allow_null=True, allow_blank=True)
    area_ha = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)

    latitude = serializers.DecimalField(max_digits=9, decimal_places=6)
    longitude = serializers.DecimalField(max_digits=9, decimal_places=6)
    location_accuracy_m = serializers.DecimalField(max_digits=8, decimal_places=2, required=False, allow_null=True)


class ReportPushSerializer(serializers.Serializer):
    external_id = serializers.UUIDField()
    client_updated_at = serializers.DateTimeField()

    plot_external_id = serializers.UUIDField()
    crop_name = serializers.CharField(max_length=80)  # server will get-or-create Crop

    season = serializers.ChoiceField(choices=["MEHER", "BELG", "OTHER"])
    year = serializers.IntegerField()

    expected_yield_kg = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    actual_yield_kg = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class SyncPushSerializer(serializers.Serializer):
    device_id = serializers.CharField(max_length=120, required=False, allow_blank=True)
    farmers = FarmerPushSerializer(many=True, required=False)
    plots = PlotPushSerializer(many=True, required=False)
    reports = ReportPushSerializer(many=True, required=False)
from rest_framework import serializers
from .models import SyncBatch


class SyncBatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = SyncBatch
        fields = "__all__"