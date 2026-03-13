
from rest_framework import permissions

class IsOrganizerOrAdmin(permissions.BasePermission):
    """
    Permissão personalizada para Organizadores e Admins (RN-002).
    - Admin do Django (is_staff/is_superuser) tem acesso total.
    - Usuário com Perfil 'admin' ou 'organizador' tem acesso.
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        # Admin do Django
        if request.user.is_staff or request.user.is_superuser:
            return True

        # Verifica perfil
        try:
            if hasattr(request.user, 'perfil'):
                return request.user.perfil.tipo_usuario in ['admin', 'organizador']
        except:
            return False
            
        return False
