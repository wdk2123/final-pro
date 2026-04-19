from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied, ValidationError

from farmers.models import Farmer, Plot
from reports.models import Report, Crop
from .serializers import SyncPushSerializer
from .models import SyncBatch

from rest_framework import viewsets
from accounts.permissions import IsAdminOrSupervisorRole
from .models import SyncBatch
from .serializers import SyncBatchSerializer

def is_admin_like(user) -> bool:
    return getattr(user, "role", None) in ["ADMIN", "SUPERVISOR"]


class SyncPushView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = SyncPushSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        admin_like = is_admin_like(user)

        farmers_in = data.get("farmers", [])
        plots_in = data.get("plots", [])
        reports_in = data.get("reports", [])

        # Create sync batch log (will rollback if transaction fails)
        batch = SyncBatch.objects.create(
            user=user,
            device_id=(data.get("device_id") or ""),
            farmers_received=len(farmers_in),
            plots_received=len(plots_in),
            reports_received=len(reports_in),
        )

        results = {"farmers": [], "plots": [], "reports": []}

        # 1) Upsert Farmers
        for f in farmers_in:
            ext = f["external_id"]
            incoming_ts = f["client_updated_at"]

            obj = Farmer.objects.filter(external_id=ext).first()

            if obj and (not admin_like) and obj.created_by_id != user.id:
                raise PermissionDenied("Cannot sync a farmer owned by another user.")

            if obj:
                if incoming_ts <= obj.client_updated_at:
                    batch.farmers_skipped_conflict += 1
                    results["farmers"].append({"external_id": str(ext), "status": "skipped_conflict"})
                    continue

                for field in ["full_name", "phone", "region", "zone", "woreda", "kebele"]:
                    setattr(obj, field, f.get(field))
                obj.client_updated_at = incoming_ts
                obj.save()

                batch.farmers_updated += 1
                results["farmers"].append({"external_id": str(ext), "status": "updated"})
            else:
                Farmer.objects.create(
                    external_id=ext,
                    client_updated_at=incoming_ts,
                    created_by=user,
                    full_name=f["full_name"],
                    phone=f.get("phone"),
                    region=f.get("region"),
                    zone=f.get("zone"),
                    woreda=f.get("woreda"),
                    kebele=f.get("kebele"),
                )
                batch.farmers_created += 1
                results["farmers"].append({"external_id": str(ext), "status": "created"})

        # 2) Upsert Plots
        for p in plots_in:
            ext = p["external_id"]
            incoming_ts = p["client_updated_at"]

            farmer = Farmer.objects.filter(external_id=p["farmer_external_id"]).first()
            if not farmer:
                batch.plots_failed += 1
                results["plots"].append(
                    {
                        "external_id": str(ext),
                        "status": "failed_missing_farmer",
                        "farmer_external_id": str(p["farmer_external_id"]),
                    }
                )
                continue

            if (not admin_like) and farmer.created_by_id != user.id:
                raise PermissionDenied("Cannot sync a plot under a farmer owned by another user.")

            obj = Plot.objects.filter(external_id=ext).first()

            if obj and (not admin_like) and obj.created_by_id != user.id:
                raise PermissionDenied("Cannot sync a plot owned by another user.")

            if obj:
                if incoming_ts <= obj.client_updated_at:
                    batch.plots_skipped_conflict += 1
                    results["plots"].append({"external_id": str(ext), "status": "skipped_conflict"})
                    continue

                obj.farmer = farmer
                obj.name = p.get("name")
                obj.area_ha = p.get("area_ha")
                obj.latitude = p["latitude"]
                obj.longitude = p["longitude"]
                obj.location_accuracy_m = p.get("location_accuracy_m")
                obj.client_updated_at = incoming_ts
                obj.save()

                batch.plots_updated += 1
                results["plots"].append({"external_id": str(ext), "status": "updated"})
            else:
                Plot.objects.create(
                    external_id=ext,
                    client_updated_at=incoming_ts,
                    created_by=user,
                    farmer=farmer,
                    name=p.get("name"),
                    area_ha=p.get("area_ha"),
                    latitude=p["latitude"],
                    longitude=p["longitude"],
                    location_accuracy_m=p.get("location_accuracy_m"),
                )
                batch.plots_created += 1
                results["plots"].append({"external_id": str(ext), "status": "created"})

        # 3) Upsert Reports
        for r in reports_in:
            ext = r["external_id"]
            incoming_ts = r["client_updated_at"]

            plot = Plot.objects.filter(external_id=r["plot_external_id"]).first()
            if not plot:
                batch.reports_failed += 1
                results["reports"].append(
                    {
                        "external_id": str(ext),
                        "status": "failed_missing_plot",
                        "plot_external_id": str(r["plot_external_id"]),
                    }
                )
                continue

            if (not admin_like) and plot.created_by_id != user.id:
                raise PermissionDenied("Cannot sync a report under a plot owned by another user.")

            crop, _ = Crop.objects.get_or_create(name=r["crop_name"])

            obj = Report.objects.filter(external_id=ext).first()

            if obj and (not admin_like) and obj.created_by_id != user.id:
                raise PermissionDenied("Cannot sync a report owned by another user.")

            if obj:
                if incoming_ts <= obj.client_updated_at:
                    batch.reports_skipped_conflict += 1
                    results["reports"].append({"external_id": str(ext), "status": "skipped_conflict"})
                    continue

                obj.plot = plot
                obj.crop = crop
                obj.season = r["season"]
                obj.year = r["year"]
                obj.expected_yield_kg = r.get("expected_yield_kg")
                obj.actual_yield_kg = r.get("actual_yield_kg")
                obj.notes = r.get("notes")
                obj.client_updated_at = incoming_ts
                obj.save()

                batch.reports_updated += 1
                results["reports"].append({"external_id": str(ext), "status": "updated"})
            else:
                Report.objects.create(
                    external_id=ext,
                    client_updated_at=incoming_ts,
                    created_by=user,
                    plot=plot,
                    crop=crop,
                    season=r["season"],
                    year=r["year"],
                    expected_yield_kg=r.get("expected_yield_kg"),
                    actual_yield_kg=r.get("actual_yield_kg"),
                    notes=r.get("notes"),
                )
                batch.reports_created += 1
                results["reports"].append({"external_id": str(ext), "status": "created"})

        batch.save()

        return Response(
            {
                "device_id": data.get("device_id", ""),
                "summary": {
                    "farmers_received": len(farmers_in),
                    "plots_received": len(plots_in),
                    "reports_received": len(reports_in),
                },
                "results": results,
                "batch_id": batch.id,
            }
        )


class SyncPullView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        admin_like = is_admin_like(user)

        since_raw = request.query_params.get("since")
        if not since_raw:
            raise ValidationError(
                {"since": "Required. Example: /api/sync/pull/?since=2026-04-17T00:00:00Z"}
            )

        since = parse_datetime(since_raw)
        if since is None:
            raise ValidationError({"since": "Invalid datetime. Use ISO-8601 like 2026-04-17T00:00:00Z"})

        if timezone.is_naive(since):
            since = timezone.make_aware(since, timezone=timezone.utc)

        farmers_qs = Farmer.objects.filter(updated_at__gt=since)
        plots_qs = Plot.objects.filter(updated_at__gt=since)
        reports_qs = Report.objects.filter(updated_at__gt=since)

        if not admin_like:
            farmers_qs = farmers_qs.filter(created_by=user)
            plots_qs = plots_qs.filter(created_by=user)
            reports_qs = reports_qs.filter(created_by=user)

        farmers = list(
            farmers_qs.values(
                "external_id",
                "client_updated_at",
                "full_name",
                "phone",
                "region",
                "zone",
                "woreda",
                "kebele",
            )
        )

        plots = list(
            plots_qs.values(
                "external_id",
                "client_updated_at",
                "farmer__external_id",
                "name",
                "area_ha",
                "latitude",
                "longitude",
                "location_accuracy_m",
            )
        )
        for p in plots:
            p["farmer_external_id"] = p.pop("farmer__external_id")

        reports = list(
            reports_qs.values(
                "external_id",
                "client_updated_at",
                "plot__external_id",
                "crop__name",
                "season",
                "year",
                "expected_yield_kg",
                "actual_yield_kg",
                "notes",
            )
        )
        for r in reports:
            r["plot_external_id"] = r.pop("plot__external_id")
            r["crop_name"] = r.pop("crop__name")

        return Response(
            {
                "server_time": timezone.now(),
                "since": since,
                "farmers": farmers,
                "plots": plots,
                "reports": reports,
            }
        )
class SyncBatchViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SyncBatch.objects.all().order_by("-created_at")
    serializer_class = SyncBatchSerializer
    permission_classes = [IsAdminOrSupervisorRole]
    filterset_fields = ["device_id", "user"]