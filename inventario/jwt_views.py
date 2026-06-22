from django.contrib.auth import authenticate

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated

from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import RegisterSerializer
from .auditoria import registrar_evento


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()
            perfil = getattr(user, 'perfil', None)

            registrar_evento(
                usuario=user.username,
                rol=perfil.tipo_usuario if perfil else None,
                tipo="REGISTER",
                descripcion="Usuario registrado en el sistema.",
                detalle={
                    "email": user.email,
                    "is_staff": user.is_staff,
                    "is_superuser": user.is_superuser,
                }
            )

            return Response(
                {
                    "mensaje": "Usuario registrado correctamente.",
                    "usuario": user.username,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "rol": perfil.tipo_usuario if perfil else None,
                    "tipo_usuario": perfil.tipo_usuario if perfil else None,
                    "nombre": perfil.nombre if perfil else None,
                    "apellido_paterno": perfil.apellido_paterno if perfil else None,
                    "is_staff": user.is_staff,
                    "is_superuser": user.is_superuser,
                },
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)

        if user is None:
            registrar_evento(
                usuario=username or "desconocido",
                rol=None,
                tipo="LOGIN_FALLIDO",
                descripcion="Intento fallido de inicio de sesión.",
                detalle={}
            )

            return Response(
                {"detail": "Credenciales inválidas."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        refresh = RefreshToken.for_user(user)
        perfil = getattr(user, 'perfil', None)

        registrar_evento(
            usuario=user.username,
            rol=perfil.tipo_usuario if perfil else None,
            tipo="LOGIN",
            descripcion="Inicio de sesión exitoso.",
            detalle={
                "email": user.email,
            }
        )

        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        })


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        perfil = getattr(request.user, 'perfil', None)

        registrar_evento(
            usuario=request.user.username,
            rol=perfil.tipo_usuario if perfil else None,
            tipo="LOGOUT",
            descripcion="Cierre de sesión.",
            detalle={
                "email": request.user.email,
            }
        )

        return Response({
            "mensaje": "Sesión cerrada correctamente."
        })


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        perfil = getattr(request.user, 'perfil', None)

        return Response({
            "id": request.user.id,
            "username": request.user.username,
            "email": request.user.email,
            "first_name": request.user.first_name,
            "last_name": request.user.last_name,
            "rol": perfil.tipo_usuario if perfil else None,
            "tipo_usuario": perfil.tipo_usuario if perfil else None,
            "nombre": perfil.nombre if perfil else None,
            "apellido_paterno": perfil.apellido_paterno if perfil else None,
            "is_staff": request.user.is_staff,
            "is_superuser": request.user.is_superuser,
        })