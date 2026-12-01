from rest_framework.permissions import BasePermission

class RolePermission(BasePermission):
    allowed_roles = ()
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and
                    (request.user.is_superuser or request.user.role in self.allowed_roles))

class IsAdminRole(RolePermission):
    allowed_roles = ("ADMIN",)

class IsAdminOrTechnician(RolePermission):
    allowed_roles = ("ADMIN", "TECHNICIAN")

class IsAdminOrAuditor(RolePermission):
    allowed_roles = ("ADMIN", "AUDITOR")
