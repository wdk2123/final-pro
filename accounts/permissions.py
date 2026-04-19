from rest_framework.permissions import BasePermission


def _role(user):
    return getattr(user, "role", None)


class IsAdminRole(BasePermission):
    """
    True for Django superuser OR role=ADMIN.
    """
    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and (u.is_superuser or _role(u) == "ADMIN"))


class IsAdminOrSupervisorRole(BasePermission):
    """
    True for Django superuser OR role in {ADMIN, SUPERVISOR}.
    """
    def has_permission(self, request, view):
        u = request.user
        return bool(
            u and u.is_authenticated and (u.is_superuser or _role(u) in ["ADMIN", "SUPERVISOR"])
        )