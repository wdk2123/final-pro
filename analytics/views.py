from datetime import timedelta
from django.utils import timezone
from django.utils.dateparse import parse_date

from django.db.models import Count, Sum
from django.db.models.functions import TruncDate

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from farmers.models import Farmer, Plot
from reports.models import Report


class StatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        is_admin = getattr(user, "role", None) in ["ADMIN", "SUPERVISOR"]

        # Optional date filters: ?from=2026-01-01&to=2026-12-31
        date_from = parse_date(request.query_params.get("from") or "")
        date_to = parse_date(request.query_params.get("to") or "")

        # default: last 30 days if no dates provided
        if not date_from and not date_to:
            date_to = timezone.now().date()
            date_from = date_to - timedelta(days=30)

        report_qs = Report.objects.all()
        farmer_qs = Farmer.objects.all()
        plot_qs = Plot.objects.all()

        if not is_admin:
            report_qs = report_qs.filter(created_by=user)
            farmer_qs = farmer_qs.filter(created_by=user)
            plot_qs = plot_qs.filter(created_by=user)

        # apply date filter on reported_at
        if date_from:
            report_qs = report_qs.filter(reported_at__date__gte=date_from)
        if date_to:
            report_qs = report_qs.filter(reported_at__date__lte=date_to)

        totals = {
            "farmers": farmer_qs.count(),
            "plots": plot_qs.count(),
            "reports": report_qs.count(),
        }

        reports_by_crop = list(
            report_qs.values("crop_id", "crop__name")
            .annotate(
                reports=Count("id"),
                expected_yield_kg_sum=Sum("expected_yield_kg"),
                actual_yield_kg_sum=Sum("actual_yield_kg"),
            )
            .order_by("-reports")
        )

        reports_by_season = list(
            report_qs.values("season")
            .annotate(reports=Count("id"))
            .order_by("-reports")
        )

        reports_over_time = list(
            report_qs.annotate(day=TruncDate("reported_at"))
            .values("day")
            .annotate(reports=Count("id"))
            .order_by("day")
        )

        return Response(
            {
                "range": {"from": str(date_from) if date_from else None,
                          "to": str(date_to) if date_to else None},
                "totals": totals,
                "reports_by_crop": reports_by_crop,
                "reports_by_season": reports_by_season,
                "reports_over_time": reports_over_time,
            }
        )