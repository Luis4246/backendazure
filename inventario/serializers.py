from rest_framework import serializers
from django.contrib.auth.models import User

from .models import (
    Pais,
    Ciudad,
    Empresa,
    Sucursal,
    Area,
    PerfilUsuario,
    CelularUsuario,
    TipoEquipo,
    Equipo,
    AsignacionEquipo,
    ServicioTecnico,
    EmpleadoServicioTecnico,
    ContratoServicioTecnico,
    EnvioServicioTecnico,
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'is_staff',
        ]


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=6)

    email = serializers.EmailField()
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)

    # Campo simple para registrar como en tu otro backend
    rol = serializers.ChoiceField(
        choices=PerfilUsuario.TIPOS_USUARIO,
        required=False,
        default='EMPLEADO'
    )

    # Campos completos del perfil, ahora opcionales
    rut = serializers.CharField(max_length=20, required=False, allow_blank=True)

    tipo_usuario = serializers.ChoiceField(
        choices=PerfilUsuario.TIPOS_USUARIO,
        required=False
    )

    nombre = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True
    )

    apellido_paterno = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True
    )

    apellido_materno = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True
    )

    fecha_nacimiento = serializers.DateField(required=False)

    edad = serializers.IntegerField(
        min_value=0,
        required=False
    )

    direccion = serializers.CharField(
        max_length=200,
        required=False,
        allow_blank=True
    )

    anexo = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True
    )

    oficina_gerente = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True
    )

    sucursal = serializers.PrimaryKeyRelatedField(
        queryset=Sucursal.objects.all(),
        required=False
    )

    area = serializers.PrimaryKeyRelatedField(
        queryset=Area.objects.all(),
        required=False,
        allow_null=True
    )

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("El nombre de usuario ya existe.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Ya existe un usuario con ese email.")
        return value

    def validate_rut(self, value):
        if value and PerfilUsuario.objects.filter(rut=value).exists():
            raise serializers.ValidationError("El RUT ya existe.")
        return value

    def create(self, validated_data):
        password = validated_data.pop('password')

        rol = validated_data.get(
            'tipo_usuario',
            validated_data.get('rol', 'EMPLEADO')
        )

        sucursal = validated_data.get('sucursal') or Sucursal.objects.first()
        area = validated_data.get('area') or Area.objects.first()

        if not sucursal:
            raise serializers.ValidationError(
                "No existe ninguna sucursal. Primero crea una sucursal."
            )

        user = User.objects.create_user(
            username=validated_data.get('username'),
            password=password,
            email=validated_data.get('email'),
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )

        if rol == 'ADMIN':
            user.is_staff = True
            user.is_superuser = True
            user.save()

        PerfilUsuario.objects.create(
            user=user,
            rut=validated_data.get('rut') or f"RUT-{user.id}",
            tipo_usuario=rol,
            nombre=validated_data.get('nombre') or user.username,
            apellido_paterno=validated_data.get('apellido_paterno') or "Sin apellido",
            apellido_materno=validated_data.get('apellido_materno') or "",
            fecha_nacimiento=validated_data.get('fecha_nacimiento') or "2000-01-01",
            edad=validated_data.get('edad') or 26,
            direccion=validated_data.get('direccion') or "Sin dirección",
            anexo=validated_data.get('anexo') or "",
            email=validated_data.get('email'),
            sucursal=sucursal,
            area=area,
            oficina_gerente=validated_data.get('oficina_gerente') or "",
        )

        return user


class PaisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pais
        fields = '__all__'


class CiudadSerializer(serializers.ModelSerializer):
    pais_nombre = serializers.CharField(
        source='pais.nombre',
        read_only=True
    )

    class Meta:
        model = Ciudad
        fields = '__all__'


class EmpresaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Empresa
        fields = '__all__'


class SucursalSerializer(serializers.ModelSerializer):
    empresa_nombre = serializers.CharField(
        source='empresa.nombre',
        read_only=True
    )
    ciudad_nombre = serializers.CharField(
        source='ciudad.nombre',
        read_only=True
    )

    class Meta:
        model = Sucursal
        fields = '__all__'


class AreaSerializer(serializers.ModelSerializer):
    empresa_nombre = serializers.CharField(
        source='empresa.nombre',
        read_only=True
    )

    class Meta:
        model = Area
        fields = '__all__'


class PerfilUsuarioSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    sucursal_nombre = serializers.CharField(
        source='sucursal.direccion',
        read_only=True
    )

    area_nombre = serializers.CharField(
        source='area.nombre',
        read_only=True
    )

    class Meta:
        model = PerfilUsuario
        fields = '__all__'


class CelularUsuarioSerializer(serializers.ModelSerializer):
    usuario_nombre = serializers.SerializerMethodField()

    class Meta:
        model = CelularUsuario
        fields = '__all__'

    def get_usuario_nombre(self, obj):
        if obj.usuario and obj.usuario.user:
            return obj.usuario.user.get_full_name() or obj.usuario.user.username
        return None


class TipoEquipoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoEquipo
        fields = '__all__'


class EquipoSerializer(serializers.ModelSerializer):
    tipo_equipo_nombre = serializers.CharField(
        source='tipo_equipo.nombre',
        read_only=True
    )

    class Meta:
        model = Equipo
        fields = '__all__'


class AsignacionEquipoSerializer(serializers.ModelSerializer):
    usuario_nombre = serializers.SerializerMethodField()
    equipo_detalle = serializers.SerializerMethodField()

    class Meta:
        model = AsignacionEquipo
        fields = '__all__'

    def get_usuario_nombre(self, obj):
        if obj.usuario and obj.usuario.user:
            return obj.usuario.user.get_full_name() or obj.usuario.user.username
        return None

    def get_equipo_detalle(self, obj):
        return str(obj.equipo)


class ServicioTecnicoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServicioTecnico
        fields = '__all__'


class EmpleadoServicioTecnicoSerializer(serializers.ModelSerializer):
    servicio_nombre = serializers.CharField(
        source='servicio_tecnico.nombre_empresa',
        read_only=True
    )

    class Meta:
        model = EmpleadoServicioTecnico
        fields = '__all__'


class ContratoServicioTecnicoSerializer(serializers.ModelSerializer):
    servicio_nombre = serializers.CharField(
        source='servicio_tecnico.nombre_empresa',
        read_only=True
    )
    empresa_nombre = serializers.CharField(
        source='empresa.nombre',
        read_only=True
    )
    tipo_equipo_nombre = serializers.CharField(
        source='tipo_equipo.nombre',
        read_only=True
    )

    class Meta:
        model = ContratoServicioTecnico
        fields = '__all__'


class EnvioServicioTecnicoSerializer(serializers.ModelSerializer):
    equipo_detalle = serializers.SerializerMethodField()

    servicio_nombre = serializers.CharField(
        source='servicio_tecnico.nombre_empresa',
        read_only=True
    )

    class Meta:
        model = EnvioServicioTecnico
        fields = '__all__'

    def get_equipo_detalle(self, obj):
        return str(obj.equipo)