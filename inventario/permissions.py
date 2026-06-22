from rest_framework.permissions import BasePermission


ROLES_VALIDOS = [
    'ADMIN',
    'EMPLEADO',
    'GERENTE',
    'INFORMATICA',
    'SERVICIO',
]


def obtener_rol(user):
    if not user or not user.is_authenticated:
        return None

    perfil = getattr(user, 'perfil', None)

    if perfil:
        return perfil.tipo_usuario

    return None


class EsAdmin(BasePermission):
    def has_permission(self, request, view):
        return obtener_rol(request.user) == 'ADMIN'


class EsGerente(BasePermission):
    def has_permission(self, request, view):
        return obtener_rol(request.user) == 'GERENTE'


class EsInformatica(BasePermission):
    def has_permission(self, request, view):
        return obtener_rol(request.user) == 'INFORMATICA'


class EsServicio(BasePermission):
    def has_permission(self, request, view):
        return obtener_rol(request.user) == 'SERVICIO'


class EsEmpleado(BasePermission):
    def has_permission(self, request, view):
        return obtener_rol(request.user) == 'EMPLEADO'


class EsAdminOInformatica(BasePermission):
    def has_permission(self, request, view):
        return obtener_rol(request.user) in ['ADMIN', 'INFORMATICA']


class EsAdminOGerente(BasePermission):
    def has_permission(self, request, view):
        return obtener_rol(request.user) in ['ADMIN', 'GERENTE']


class EstaAutenticadoYConRol(BasePermission):
    def has_permission(self, request, view):
        return obtener_rol(request.user) in ROLES_VALIDOS