from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    PaisViewSet,
    CiudadViewSet,
    EmpresaViewSet,
    SucursalViewSet,
    AreaViewSet,
    PerfilUsuarioViewSet,
    CelularUsuarioViewSet,
    TipoEquipoViewSet,
    EquipoViewSet,
    AsignacionEquipoViewSet,
    ServicioTecnicoViewSet,
    EmpleadoServicioTecnicoViewSet,
    ContratoServicioTecnicoViewSet,
    EnvioServicioTecnicoViewSet,

    # ACCIONES DEL SISTEMA
    equipos_disponibles,
    mis_equipos,
    solicitar_equipo,
    devolver_equipo,
    reportar_falla,

    # AUDITORÍA COSMOS DB
    auditoria_eventos,
    auditoria_estadisticas,
)

router = DefaultRouter()

router.register(r'paises', PaisViewSet)
router.register(r'ciudades', CiudadViewSet)
router.register(r'empresas', EmpresaViewSet)
router.register(r'sucursales', SucursalViewSet)
router.register(r'areas', AreaViewSet)
router.register(r'usuarios', PerfilUsuarioViewSet)
router.register(r'celulares', CelularUsuarioViewSet)
router.register(r'tipos-equipo', TipoEquipoViewSet)
router.register(r'equipos', EquipoViewSet)
router.register(r'asignaciones', AsignacionEquipoViewSet)
router.register(r'servicios-tecnicos', ServicioTecnicoViewSet)
router.register(r'empleados-servicio', EmpleadoServicioTecnicoViewSet)
router.register(r'contratos-servicio', ContratoServicioTecnicoViewSet)
router.register(r'envios-servicio', EnvioServicioTecnicoViewSet)

urlpatterns = [
    path('', include(router.urls)),

    # ACCIONES DEL SISTEMA
    path('equipos-disponibles/', equipos_disponibles, name='equipos_disponibles'),
    path('mis-equipos/', mis_equipos, name='mis_equipos'),
    path('solicitar-equipo/', solicitar_equipo, name='solicitar_equipo'),
    path('devolver-equipo/', devolver_equipo, name='devolver_equipo'),
    path('reportar-falla/', reportar_falla, name='reportar_falla'),

    # AUDITORÍA COSMOS DB
    path('auditoria/', auditoria_eventos, name='auditoria_eventos'),
    path('auditoria/estadisticas/', auditoria_estadisticas, name='auditoria_estadisticas'),
]