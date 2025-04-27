from rest_framework import permissions

# Permiso para validar que el rol solo sea usuario
class IsUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.tipo_usuario == 'usuario'
# Permiso para validar que el rol solo sea admin
class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.tipo_usuario == 'admin'
# Permiso para validar que el rol solo sea soporte
class IsSoporte(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.tipo_usuario == 'soporte'
# Permiso para validar que el rol solo sea admin o soporte
class IsDesktop(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.tipo_usuario in ['soporte', 'admin']
    
class IsAdmins(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        tipo_usuario = getattr(request.user, 'tipo_usuario', None)
        return tipo_usuario == 'admin' or request.user.is_staff
