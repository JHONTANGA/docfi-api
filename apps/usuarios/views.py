from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate,get_user_model
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from apps.usuarios.serializers import LoginSerializer, UsuarioRegisterSerializer, UsuarioListadoSerializer, CambiarRolUsuarioSerializer, ActualizarUsuarioSerializer,EnviarCodigoSerializer
from apps.usuarios.models import Usuario,EmailVerification
from apps.usuarios.permissions import IsAdmin, IsSoporte, IsDesktop,IsAdmins
from apps.auditoria.middleware.auditoria_user import set_current_user
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import random

class LoginAPIView(APIView):
    
    @swagger_auto_schema(request_body=LoginSerializer)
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

# Inicio de sesión restringido para administradores
class LoginAdminAPIView(APIView):
    #permission_classes = [IsDesktop]
    @swagger_auto_schema(request_body=LoginSerializer)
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
            # Verificar si el usuario tiene el rol de admin o soporte
            if user.tipo_usuario != 'admin' and user.tipo_usuario != 'soporte':
                return Response(
                    {"detail": "Acceso denegado. Solo los administradores o perosnal de soporte pueden iniciar sesión."},
                    status=status.HTTP_403_FORBIDDEN
                )
            # Genera y retorna el token JWT
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            })
        else:
            return Response({"detail": "Credenciales incorrectas"}, status=status.HTTP_401_UNAUTHORIZED)
        
# Vista para registro general de nuevos usuarios      
class RegisterAPIView(APIView):
    @swagger_auto_schema(request_body=UsuarioRegisterSerializer)
    def post(self, request):
        serializer = UsuarioRegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Usuario registrado exitosamente."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Obtener Información De la cuenta autenticada  
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_data(request):
    if request.user.is_authenticated:
        user = request.user
        return Response({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
            'telefono': user.telefono,
            'direccion': user.direccion,
            'tipo_documento': user.tipo_documento,
            'numero_documento': user.numero_documento,
            'fecha_nacimiento': user.fecha_nacimiento,
            'direccion': user.direccion,
            'tipo_usuario': user.tipo_usuario
        }, status=status.HTTP_200_OK)
    return Response({'message': 'No autenticado'}, status=401)

# Obtener datos de usuario por ID
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def obtenerUsuarioID(request, idUsuario):
    try:
        usuario = Usuario.objects.get(id=idUsuario)
    except Usuario.DoesNotExist:
        return Response({"detail": "Usuario no encontrado"}, status=status.HTTP_404_NOT_FOUND)

    return Response({
        'id': usuario.id,
        'username': usuario.username,
        'email': usuario.email,
        'first_name': usuario.first_name,
        'last_name': usuario.last_name,
        'telefono': usuario.telefono,
        'direccion': usuario.direccion,
        'tipo_documento': usuario.tipo_documento,
        'numero_documento': usuario.numero_documento,
        'fecha_nacimiento': usuario.fecha_nacimiento,
        'tipo_usuario': usuario.tipo_usuario,
        'is_active': usuario.is_active,
    }, status=status.HTTP_200_OK)


# Obtener listado de usuarios + busqueda
@api_view(['GET'])
@permission_classes([IsAuthenticated,IsAdmins])
def listadoUsuariosView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1
    nombre = request.GET.get('nombre', '')

    if nombre == '':
        usuarios = Usuario.objects.filter()
    else:
        # Filtrar los usuarios por nombre ingresado en busqueda, buscar coincidencias por Nombre o Apellido
        usuarios = Usuario.objects.filter(Q(first_name__icontains=nombre) | Q(last_name__icontains=nombre))

    # Paginación
    page = request.GET.get('page', 1)
    paginator = Paginator(usuarios, 10)
    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    serializer = UsuarioListadoSerializer(data, context={'request': request}, many=True)

    if data.has_next():
        nextPage = data.next_page_number()
    if data.has_previous():
        previousPage = data.previous_page_number()

    return Response({
        'data': serializer.data,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': 'usuario/listado/?nombre=' + nombre + '&page=' + str(nextPage),
        'prevlink': 'usuario/listado/?nombre=' + nombre + '&page=' + str(previousPage)
    })

# Activar Usuario
@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdmins])
def activarUsuarioView(request, **kwargs):
    set_current_user(request.user)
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
@permission_classes([IsAuthenticated, IsAdmins])
def desactivarUsuarioView(request, **kwargs):
    set_current_user(request.user)
    # Obtener Argumentos de la petición
    idUsuario = kwargs.get('idUsuario')
    try:
        usuario = Usuario.objects.get(id=idUsuario)
    except Usuario.DoesNotExist:
        return Response({"Detail": "Usuario no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        
    usuario.is_active = False
    usuario.save()
    return Response({"Message": "Usuario desactivado"}, status=status.HTTP_200_OK)

# Cambiar Rol del usuario por parte de Administradores
# Recibe ID del usuario y el rol como string
# Roles: usuario, soporte, admin
@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdmins])
def cambiarRolUsuarioView(request, **kwargs):
    set_current_user(request.user)
    # Obtener Argumentos de la petición
    idUsuario = kwargs.get('idUsuario')
    rol = kwargs.get('rol')

    # Consultar usuario
    try:
        usuario = Usuario.objects.get(id=idUsuario)
    except Usuario.DoesNotExist:
        return Response({"detail": "No se ha encontrado un usuario con este id"},status=status.HTTP_404_NOT_FOUND)
    
    serializer = CambiarRolUsuarioSerializer(usuario, data={"tipo_usuario": rol}, partial=True)
    
    if serializer.is_valid():
        # Validar tipo de usuario recibido en los argumentos de la petición
        match rol:
            case "usuario":
                serializer.save()
                return Response({"message": "Tipo de usuario actualizado a: usuario"},status=status.HTTP_200_OK)
            case "soporte":
                serializer.save()
                return Response({"message": "Tipo de usuario actualizado a: soporte"},status=status.HTTP_200_OK)
            case "admin":
                serializer.save()
                return Response({"message": "Tipo de usuario actualizado a: admin"},status=status.HTTP_200_OK)
            case _:
                return Response({"detail": "Tipo de usuario no valido, Opciones: usuario, soporte, admin"},status=status.HTTP_400_BAD_REQUEST)
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

# Vista para actualizar información basica de un usuario
@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def actualizarUsuarioView(request, **kwargs):
    set_current_user(request.user)    
    # Obtener Argumentos de la petición
    idUsuario = kwargs.get('idUsuario')

    # Consultar usuario
    try:
        usuario = Usuario.objects.get(id=idUsuario)
    except Usuario.DoesNotExist:
        return Response({"detail": "No se ha encontrado un usuario con este id"},status=status.HTTP_404_NOT_FOUND)
    
    serializer = ActualizarUsuarioSerializer(usuario, data=request.data, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Datos del usuario actualizados"},status=status.HTTP_200_OK)
            
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

class EnviarCodigoVerificacionView(APIView):
    @swagger_auto_schema(request_body=EnviarCodigoSerializer)
    def post(self, request):
        serializer = EnviarCodigoSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            try:
                usuario = Usuario.objects.get(email=email)
            except Usuario.DoesNotExist:
                return Response({"detail": "No existe un usuario con ese correo."}, status=status.HTTP_404_NOT_FOUND)

            # Generar o actualizar código de verificación
            codigo_obj, _ = EmailVerification.objects.get_or_create(user=usuario)
            codigo = ''.join(random.choices('0123456789', k=6))
            codigo_obj.code = codigo
            codigo_obj.save()

            # Enviar el código por correo
            usuario.email_user(
                subject="Código de verificación",
                message=f"Tu código de verificación es: {codigo}",
            )

            return Response({"mensaje": "Código enviado al correo."}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)