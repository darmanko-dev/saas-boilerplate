from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Object-level permission: only the creator can access."""

    def has_object_permission(self, request, view, obj):
        if hasattr(obj, "user"):
            return obj.user == request.user
        if hasattr(obj, "created_by"):
            return obj.created_by == request.user
        return False


class IsTenantAdmin(BasePermission):
    """Only tenant admins can access."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "admin"
        )


class IsStaffOrReadOnly(BasePermission):
    """Staff can write, others can only read."""

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return request.user and request.user.is_staff
