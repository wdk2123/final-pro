from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Crop, Report
from .serializers import CropSerializer, ReportSerializer
from accounts.permissions import IsAdminOrSupervisorRole


class CropViewSet(viewsets.ModelViewSet):
    queryset = Crop.objects.all().order_by("name")
    serializer_class = CropSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminOrSupervisorRole()]


class ReportViewSet(viewsets.ModelViewSet):
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["plot", "crop", "season", "year"]

    def get_queryset(self):
        user = self.request.user
        qs = Report.objects.all().order_by("-created_at")
        if getattr(user, "role", None) in ["ADMIN", "SUPERVISOR"] or user.is_superuser:
            return qs
        return qs.filter(created_by=user)

    def perform_create(self, serializer):
        user = self.request.user
        plot = serializer.validated_data["plot"]

        # enumerator can only create reports for plots they created
        if getattr(user, "role", None) not in ["ADMIN", "SUPERVISOR"] and not user.is_superuser:
            if plot.created_by_id != user.id:
                raise PermissionDenied("You can only create reports for plots you registered.")

        serializer.save(created_by=user)

    def perform_destroy(self, instance):
        # Only ADMIN can delete reports
        user = self.request.user
        if not (user.is_superuser or getattr(user, "role", None) == "ADMIN"):
            raise PermissionDenied("Only ADMIN can delete reports.")
        super().perform_destroy(instance)