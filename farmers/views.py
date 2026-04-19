from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Farmer, Plot
from .serializers import FarmerSerializer, PlotSerializer


class FarmerViewSet(viewsets.ModelViewSet):
    serializer_class = FarmerSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or getattr(user, "role", None) in ["ADMIN", "SUPERVISOR"]:
            return Farmer.objects.all().order_by("-created_at")
        return Farmer.objects.filter(created_by=user).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def perform_destroy(self, instance):
        user = self.request.user
        if not (user.is_superuser or getattr(user, "role", None) == "ADMIN"):
            raise PermissionDenied("Only ADMIN can delete farmers.")
        super().perform_destroy(instance)


class PlotViewSet(viewsets.ModelViewSet):
    serializer_class = PlotSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["farmer"]

    def get_queryset(self):
        user = self.request.user
        qs = Plot.objects.all().order_by("-created_at")
        if user.is_superuser or getattr(user, "role", None) in ["ADMIN", "SUPERVISOR"]:
            return qs
        return qs.filter(created_by=user)

    def perform_create(self, serializer):
        user = self.request.user
        farmer = serializer.validated_data["farmer"]

        # enumerator can only create plots for their own farmers
        if not (user.is_superuser or getattr(user, "role", None) in ["ADMIN", "SUPERVISOR"]):
            if farmer.created_by_id != user.id:
                raise PermissionDenied("You can only add plots to farmers you registered.")

        serializer.save(created_by=user)

    def perform_destroy(self, instance):
        user = self.request.user
        if not (user.is_superuser or getattr(user, "role", None) == "ADMIN"):
            raise PermissionDenied("Only ADMIN can delete plots.")
        super().perform_destroy(instance)