from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate,get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from apps.usuarios.serializers import UsuarioRegisterSerializer, UsuarioEstadoSerializer
from apps.usuarios.models import Usuario

class LoginAPIView(APIView):
    def post(self, request, *args, **kwargs):
        # Obtener datos de la petición
        username = request.data.get('username')
        password = request.data.get('password')

        # Validar si se ingresaron datos en la petición
        if not username or not password:
            return Response(
                {"detail": "Se requieren 'username' y 'password' para autenticarse"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validar existencia del usuario en la base de datos
        User = get_user_model()
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            try:
                user = User.objects.get(email=username)
            except User.DoesNotExist:
                try:
                    user = User.objects.get(numero_documento=username)
                except User.DoesNotExist:
                    return Response(
                        {"detail": "No se encontró una cuenta con el nombre de usuario o correo proporcionado"},
                        status=status.HTTP_404_NOT_FOUND
                    )

        # Autentica al usuario con el backend personalizado
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # Genera y retorna el token JWT
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            })
        else:
            return Response({"detail": "Credenciales incorrectas"}, status=status.HTTP_401_UNAUTHORIZED)

class RegisterAPIView(APIView):
    def post(self, request):
        serializer = UsuarioRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({"message": "Usuario registrado exitosamente."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_data(request):
    if request.user.is_authenticated:
        user = request.user
        return Response({
            'id': user.id,
            'username': user.username,
            'email': user.email
        })
    return Response({'message': 'No autenticado'}, status=401)

# Activar Usuario
@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdminUser])
def activarUsuarioView(self, **kwargs):
    # Obtener Argumentos de la petición
    idUsuario = kwargs.get('idUsuario')
    try:
        usuario = Usuario.objects.get(id=idUsuario)
    except Usuario.DoesNotExist:
        return Response({"Detail": "Usuario no encontrado"}, status=status.HTTP_404_NOT_FOUND)
    
    usuario.is_active = True
    usuario.save()
    return Response({"Message": "Usuario activado"}, status=status.HTTP_200_OK)

# Desactivar Usuario
@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdminUser])
def desactivarUsuarioView(self, **kwargs):
    # Obtener Argumentos de la petición
    idUsuario = kwargs.get('idUsuario')
    try:
        usuario = Usuario.objects.get(id=idUsuario)
    except Usuario.DoesNotExist:
        return Response({"Detail": "Usuario no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        
    usuario.is_active = False
    usuario.save()
    return Response({"Message": "Usuario desactivado"}, status=status.HTTP_200_OK)
    