from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone

from .models import *
from .serializers import *
from .permissions import EsAdmin
from .auditoria import registrar_evento
from .cosmos import obtener_contenedor_cosmos


class AuditoriaAdminMixin:
    def registrar_accion_admin(self, tipo, descripcion, instancia):
        request = self.request
        perfil = getattr(request.user, 'perfil', None)

        registrar_evento(
            usuario=request.user.username,
            rol=perfil.tipo_usuario if perfil else None,
            tipo=tipo,
            descripcion=descripcion,
            detalle={
                "modelo": instancia.__class__.__name__,
                "id": instancia.id,
                "valor": str(instancia),
            }
        )

    def perform_create(self, serializer):
        instancia = serializer.save()
        self.registrar_accion_admin(
            tipo=f"CREAR_{instancia.__class__.__name__.upper()}",
            descripcion=f"Se creó un registro de {instancia.__class__.__name__}.",
            instancia=instancia
        )

    def perform_update(self, serializer):
        instancia = serializer.save()
        self.registrar_accion_admin(
            tipo=f"EDITAR_{instancia.__class__.__name__.upper()}",
            descripcion=f"Se editó un registro de {instancia.__class__.__name__}.",
            instancia=instancia
        )

    def perform_destroy(self, instance):
        self.registrar_accion_admin(
            tipo=f"ELIMINAR_{instance.__class__.__name__.upper()}",
            descripcion=f"Se eliminó un registro de {instance.__class__.__name__}.",
            instancia=instance
        )
        instance.delete()


class PaisViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = Pais.objects.all()
    serializer_class = PaisSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class CiudadViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = Ciudad.objects.all()
    serializer_class = CiudadSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class EmpresaViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = Empresa.objects.all()
    serializer_class = EmpresaSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class SucursalViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = Sucursal.objects.all()
    serializer_class = SucursalSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class AreaViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = Area.objects.all()
    serializer_class = AreaSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class PerfilUsuarioViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = PerfilUsuario.objects.all()
    serializer_class = PerfilUsuarioSerializer

    def get_permissions(self):
        return [EsAdmin()]


class CelularUsuarioViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = CelularUsuario.objects.all()
    serializer_class = CelularUsuarioSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class TipoEquipoViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = TipoEquipo.objects.all()
    serializer_class = TipoEquipoSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class EquipoViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = Equipo.objects.all()
    serializer_class = EquipoSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class AsignacionEquipoViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = AsignacionEquipo.objects.all()
    serializer_class = AsignacionEquipoSerializer

    def get_permissions(self):
        return [EsAdmin()]


class ServicioTecnicoViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = ServicioTecnico.objects.all()
    serializer_class = ServicioTecnicoSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class EmpleadoServicioTecnicoViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = EmpleadoServicioTecnico.objects.all()
    serializer_class = EmpleadoServicioTecnicoSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class ContratoServicioTecnicoViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = ContratoServicioTecnico.objects.all()
    serializer_class = ContratoServicioTecnicoSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [EsAdmin()]
        return [IsAuthenticated()]


class EnvioServicioTecnicoViewSet(AuditoriaAdminMixin, viewsets.ModelViewSet):
    queryset = EnvioServicioTecnico.objects.all()
    serializer_class = EnvioServicioTecnicoSerializer

    def get_permissions(self):
        return [EsAdmin()]


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def equipos_disponibles(request):
    equipos = Equipo.objects.filter(disponible=True).select_related('tipo_equipo')

    data = []

    for equipo in equipos:
        data.append({
            "id": equipo.id,
            "numero_serie": equipo.numero_serie,
            "tipo_equipo": equipo.tipo_equipo.nombre,
            "marca": equipo.marca,
            "modelo": equipo.modelo,
            "es_reemplazo": equipo.es_reemplazo,
            "disponible": equipo.disponible,
        })

    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mis_equipos(request):
    perfil = getattr(request.user, 'perfil', None)

    if not perfil:
        return Response(
            {"error": "El usuario no tiene perfil asociado."},
            status=status.HTTP_400_BAD_REQUEST
        )

    asignaciones = AsignacionEquipo.objects.filter(
        usuario=perfil,
        activo=True
    ).select_related('equipo', 'equipo__tipo_equipo')

    data = []

    for asignacion in asignaciones:
        data.append({
            "asignacion_id": asignacion.id,
            "equipo_id": asignacion.equipo.id,
            "numero_serie": asignacion.equipo.numero_serie,
            "tipo_equipo": asignacion.equipo.tipo_equipo.nombre,
            "marca": asignacion.equipo.marca,
            "modelo": asignacion.equipo.modelo,
            "fecha_entrega": asignacion.fecha_entrega,
            "fecha_devolucion": asignacion.fecha_devolucion,
            "es_reemplazo": asignacion.equipo.es_reemplazo,
            "disponible": asignacion.equipo.disponible,
            "activo": asignacion.activo,
        })

    return Response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def solicitar_equipo(request):
    perfil = getattr(request.user, 'perfil', None)

    if not perfil:
        return Response(
            {"error": "El usuario no tiene perfil asociado."},
            status=status.HTTP_400_BAD_REQUEST
        )

    equipo_id = request.data.get('equipo_id')

    if not equipo_id:
        return Response(
            {"error": "Debes enviar equipo_id."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        equipo = Equipo.objects.get(id=equipo_id)
    except Equipo.DoesNotExist:
        return Response(
            {"error": "El equipo no existe."},
            status=status.HTTP_404_NOT_FOUND
        )

    if not equipo.disponible:
        return Response(
            {"error": "El equipo no está disponible."},
            status=status.HTTP_400_BAD_REQUEST
        )

    asignacion = AsignacionEquipo.objects.create(
        usuario=perfil,
        equipo=equipo,
        fecha_entrega=timezone.now().date(),
        activo=True
    )

    equipo.disponible = False
    equipo.save()

    registrar_evento(
        usuario=request.user.username,
        rol=perfil.tipo_usuario,
        tipo="SOLICITAR_EQUIPO",
        descripcion="El usuario solicitó un equipo.",
        detalle={
            "asignacion_id": asignacion.id,
            "equipo_id": equipo.id,
            "numero_serie": equipo.numero_serie,
            "tipo_equipo": equipo.tipo_equipo.nombre,
            "marca": equipo.marca,
            "modelo": equipo.modelo,
        }
    )

    return Response(
        {
            "mensaje": "Equipo solicitado y asignado correctamente.",
            "asignacion_id": asignacion.id,
            "equipo": {
                "id": equipo.id,
                "numero_serie": equipo.numero_serie,
                "tipo_equipo": equipo.tipo_equipo.nombre,
                "marca": equipo.marca,
                "modelo": equipo.modelo,
            }
        },
        status=status.HTTP_201_CREATED
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def devolver_equipo(request):
    perfil = getattr(request.user, 'perfil', None)

    if not perfil:
        return Response(
            {"error": "El usuario no tiene perfil asociado."},
            status=status.HTTP_400_BAD_REQUEST
        )

    asignacion_id = request.data.get('asignacion_id')

    if not asignacion_id:
        return Response(
            {"error": "Debes enviar asignacion_id."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        asignacion = AsignacionEquipo.objects.get(
            id=asignacion_id,
            usuario=perfil,
            activo=True
        )
    except AsignacionEquipo.DoesNotExist:
        return Response(
            {"error": "Asignación no encontrada o ya fue devuelta."},
            status=status.HTTP_404_NOT_FOUND
        )

    asignacion.fecha_devolucion = timezone.now().date()
    asignacion.activo = False
    asignacion.save()

    equipo = asignacion.equipo
    equipo.disponible = True
    equipo.save()

    registrar_evento(
        usuario=request.user.username,
        rol=perfil.tipo_usuario,
        tipo="DEVOLVER_EQUIPO",
        descripcion="El usuario devolvió un equipo.",
        detalle={
            "asignacion_id": asignacion.id,
            "equipo_id": equipo.id,
            "numero_serie": equipo.numero_serie,
            "marca": equipo.marca,
            "modelo": equipo.modelo,
            "fecha_devolucion": str(asignacion.fecha_devolucion),
        }
    )

    return Response({
        "mensaje": "Equipo devuelto correctamente.",
        "asignacion_id": asignacion.id,
        "equipo_id": equipo.id,
        "numero_serie": equipo.numero_serie,
        "fecha_devolucion": asignacion.fecha_devolucion,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reportar_falla(request):
    perfil = getattr(request.user, 'perfil', None)

    if not perfil:
        return Response(
            {"error": "El usuario no tiene perfil asociado."},
            status=status.HTTP_400_BAD_REQUEST
        )

    asignacion_id = request.data.get('asignacion_id')
    motivo_falla = request.data.get('motivo_falla')
    servicio_tecnico_id = request.data.get('servicio_tecnico_id')
    empleado_retira_id = request.data.get('empleado_retira_id')

    if not asignacion_id or not motivo_falla or not servicio_tecnico_id:
        return Response(
            {"error": "Debes enviar asignacion_id, motivo_falla y servicio_tecnico_id."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        asignacion = AsignacionEquipo.objects.get(
            id=asignacion_id,
            usuario=perfil,
            activo=True
        )
    except AsignacionEquipo.DoesNotExist:
        return Response(
            {"error": "Asignación no encontrada o no pertenece al usuario."},
            status=status.HTTP_404_NOT_FOUND
        )

    try:
        servicio_tecnico = ServicioTecnico.objects.get(id=servicio_tecnico_id)
    except ServicioTecnico.DoesNotExist:
        return Response(
            {"error": "El servicio técnico no existe."},
            status=status.HTTP_404_NOT_FOUND
        )

    empleado_retira = None

    if empleado_retira_id:
        try:
            empleado_retira = EmpleadoServicioTecnico.objects.get(id=empleado_retira_id)
        except EmpleadoServicioTecnico.DoesNotExist:
            return Response(
                {"error": "El empleado de servicio técnico no existe."},
                status=status.HTTP_404_NOT_FOUND
            )

    envio = EnvioServicioTecnico.objects.create(
        equipo=asignacion.equipo,
        servicio_tecnico=servicio_tecnico,
        empleado_retira=empleado_retira,
        fecha_entrega_servicio=timezone.now().date(),
        fecha_estimada_devolucion=timezone.now().date(),
        motivo_falla=motivo_falla
    )

    registrar_evento(
        usuario=request.user.username,
        rol=perfil.tipo_usuario,
        tipo="REPORTAR_FALLA",
        descripcion="El usuario reportó una falla de equipo.",
        detalle={
            "envio_id": envio.id,
            "asignacion_id": asignacion.id,
            "equipo_id": asignacion.equipo.id,
            "numero_serie": asignacion.equipo.numero_serie,
            "marca": asignacion.equipo.marca,
            "modelo": asignacion.equipo.modelo,
            "servicio_tecnico": servicio_tecnico.nombre_empresa,
            "empleado_retira": str(empleado_retira) if empleado_retira else None,
            "motivo_falla": motivo_falla,
            "fecha_entrega_servicio": str(envio.fecha_entrega_servicio),
            "fecha_estimada_devolucion": str(envio.fecha_estimada_devolucion),
        }
    )

    return Response(
        {
            "mensaje": "Falla reportada y equipo enviado a servicio técnico.",
            "envio_id": envio.id,
            "equipo": {
                "id": asignacion.equipo.id,
                "numero_serie": asignacion.equipo.numero_serie,
                "marca": asignacion.equipo.marca,
                "modelo": asignacion.equipo.modelo,
            },
            "servicio_tecnico": servicio_tecnico.nombre_empresa,
            "motivo_falla": envio.motivo_falla,
            "fecha_entrega_servicio": envio.fecha_entrega_servicio,
            "fecha_estimada_devolucion": envio.fecha_estimada_devolucion,
        },
        status=status.HTTP_201_CREATED
    )


@api_view(['GET'])
@permission_classes([EsAdmin])
def auditoria_eventos(request):
    container = obtener_contenedor_cosmos()

    usuario = request.GET.get('usuario')
    tipo = request.GET.get('tipo')
    fecha = request.GET.get('fecha')

    condiciones = []
    parametros = []

    if usuario:
        condiciones.append("c.usuario = @usuario")
        parametros.append({"name": "@usuario", "value": usuario})

    if tipo:
        condiciones.append("c.tipo = @tipo")
        parametros.append({"name": "@tipo", "value": tipo})

    if fecha:
        condiciones.append("STARTSWITH(c.fecha, @fecha)")
        parametros.append({"name": "@fecha", "value": fecha})

    query = "SELECT * FROM c"

    if condiciones:
        query += " WHERE " + " AND ".join(condiciones)

    query += " ORDER BY c.fecha DESC"

    eventos = list(container.query_items(
        query=query,
        parameters=parametros,
        enable_cross_partition_query=True
    ))

    return Response(eventos)


@api_view(['GET'])
@permission_classes([EsAdmin])
def auditoria_estadisticas(request):
    container = obtener_contenedor_cosmos()

    query = """
    SELECT c.tipo, COUNT(1) AS total
    FROM c
    GROUP BY c.tipo
    """

    resultados = list(container.query_items(
        query=query,
        enable_cross_partition_query=True
    ))

    return Response(resultados)