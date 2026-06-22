from django.db import models
from django.contrib.auth.models import User


class Pais(models.Model):
    codigo = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Ciudad(models.Model):
    codigo = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=100)
    pais = models.ForeignKey(Pais, on_delete=models.CASCADE, related_name='ciudades')

    def __str__(self):
        return f'{self.nombre}, {self.pais.nombre}'


class Empresa(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)

    def __str__(self):
        return self.nombre


class Sucursal(models.Model):
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='sucursales')
    ciudad = models.ForeignKey(Ciudad, on_delete=models.CASCADE, related_name='sucursales')
    numero = models.PositiveIntegerField()
    direccion = models.CharField(max_length=200)
    telefono = models.CharField(max_length=30)

    def __str__(self):
        return f'{self.empresa.nombre} - {self.direccion}'


class Area(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=100)
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='areas')

    def __str__(self):
        return self.nombre


class PerfilUsuario(models.Model):
    TIPOS_USUARIO = [
        ('ADMIN', 'Administrador'),
        ('EMPLEADO', 'Empleado'),
        ('GERENTE', 'Gerente'),
        ('INFORMATICA', 'Informática'),
        ('SERVICIO', 'Servicio Técnico'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    rut = models.CharField(max_length=20, unique=True)
    tipo_usuario = models.CharField(max_length=20, choices=TIPOS_USUARIO)
    nombre = models.CharField(max_length=100)
    apellido_paterno = models.CharField(max_length=100)
    apellido_materno = models.CharField(max_length=100, blank=True, null=True)
    fecha_nacimiento = models.DateField()
    edad = models.PositiveIntegerField()
    direccion = models.CharField(max_length=200)
    anexo = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField()
    sucursal = models.ForeignKey(Sucursal, on_delete=models.CASCADE, related_name='usuarios')
    area = models.ForeignKey(Area, on_delete=models.SET_NULL, null=True, blank=True, related_name='usuarios')
    oficina_gerente = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f'{self.nombre} {self.apellido_paterno}'


class CelularUsuario(models.Model):
    usuario = models.ForeignKey(PerfilUsuario, on_delete=models.CASCADE, related_name='celulares')
    numero = models.CharField(max_length=30)

    def __str__(self):
        return self.numero


class TipoEquipo(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Equipo(models.Model):
    numero_serie = models.CharField(max_length=100, unique=True)
    tipo_equipo = models.ForeignKey(TipoEquipo, on_delete=models.CASCADE, related_name='equipos')
    marca = models.CharField(max_length=100)
    modelo = models.CharField(max_length=100)
    es_reemplazo = models.BooleanField(default=False)
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.tipo_equipo.nombre} {self.marca} {self.modelo}'


class AsignacionEquipo(models.Model):
    usuario = models.ForeignKey(PerfilUsuario, on_delete=models.CASCADE, related_name='asignaciones')
    equipo = models.ForeignKey(Equipo, on_delete=models.CASCADE, related_name='asignaciones')
    fecha_entrega = models.DateField()
    fecha_devolucion = models.DateField(blank=True, null=True)
    acta_entrega = models.CharField(max_length=200, blank=True, null=True)
    acta_devolucion = models.CharField(max_length=200, blank=True, null=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.equipo} asignado a {self.usuario}'


class ServicioTecnico(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    nombre_empresa = models.CharField(max_length=150)

    def __str__(self):
        return self.nombre_empresa


class EmpleadoServicioTecnico(models.Model):
    servicio_tecnico = models.ForeignKey(ServicioTecnico, on_delete=models.CASCADE, related_name='empleados')
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    telefono = models.CharField(max_length=30, blank=True, null=True)

    def __str__(self):
        return f'{self.nombre} {self.apellido}'


class ContratoServicioTecnico(models.Model):
    servicio_tecnico = models.ForeignKey(ServicioTecnico, on_delete=models.CASCADE, related_name='contratos')
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='contratos_servicio')
    tipo_equipo = models.ForeignKey(TipoEquipo, on_delete=models.CASCADE, related_name='contratos_servicio')
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.servicio_tecnico} - {self.empresa} - {self.tipo_equipo}'


class EnvioServicioTecnico(models.Model):
    equipo = models.ForeignKey(Equipo, on_delete=models.CASCADE, related_name='envios_servicio')
    servicio_tecnico = models.ForeignKey(ServicioTecnico, on_delete=models.CASCADE, related_name='envios')
    empleado_retira = models.ForeignKey(
        EmpleadoServicioTecnico,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='retiros'
    )
    empleado_devuelve = models.ForeignKey(
        EmpleadoServicioTecnico,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='devoluciones'
    )
    fecha_entrega_servicio = models.DateField()
    fecha_estimada_devolucion = models.DateField()
    fecha_devolucion_real = models.DateField(blank=True, null=True)
    motivo_falla = models.TextField()
    acta_servicio = models.CharField(max_length=200, blank=True, null=True)

    def __str__(self):
        return f'{self.equipo} enviado a {self.servicio_tecnico}'