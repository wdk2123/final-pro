from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied

from .models import User
from .serializers import MeSerializer, UserSerializer, UserCreateSerializer
from .permissions import IsAdminRole, IsAdminOrSupervisorRole


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(MeSerializer(request.user).data)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("id")

    def get_permissions(self):
        # Read-only for Admin/Supervisor
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated(), IsAdminOrSupervisorRole()]

        # Write actions: Admin only
        return [IsAuthenticated(), IsAdminRole()]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        return UserSerializer

    def perform_destroy(self, instance):
        # extra safety (optional)
        if not (self.request.user.is_superuser or getattr(self.request.user, "role", None) == "ADMIN"):
            raise PermissionDenied("Only ADMIN can delete users.")
        super().perform_destroy(instance)