from datetime import datetime
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate,get_user_model
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.utils.crypto import get_random_string
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from apps.documentos.models import Documento
from apps.reportes.models import Reporte
from apps.usuarios.serializers import CambiarContraSerializer, RecuperarContraSerializer, LoginSerializer, UsuarioRegisterSerializer, UsuarioListadoSerializer, CambiarRolUsuarioSerializer, ActualizarUsuarioSerializer,ActualizarPerfilSerializer,EnviarCodigoSerializer, ValidarIdentidadFechaSerializer
from apps.usuarios.models import Usuario,EmailVerification
from apps.usuarios.permissions import IsAdmin, IsSoporte, IsDesktop,IsAdmins, IsUser
from apps.auditoria.middleware.auditoria_user import set_current_user
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import random

class LoginAPIView(APIView):
    @swagger_auto_schema(request_body=LoginSerializer)
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response({"detail": "Se requieren 'username' y 'password'"}, status=400)

        User = get_user_model()
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            try:
                user = User.objects.get(email=username)
            except User.DoesNotExist:
                return Response({"detail": "Usuario no encontrado"}, status=404)

        user = authenticate(request, username=user.username, password=password)
        if not user:
            return Response({"detail": "Credenciales inválidas"}, status=401)

        # Generar código de verificación
        codigo_obj, _ = EmailVerification.objects.get_or_create(user=user)
        codigo_obj.generate_code()
        user.email_user(
            subject="Código de verificación",
            message=f"Tu código de verificación es: {codigo_obj.code}"
        )
        print(Response.status_code)
        return Response({"mensaje": "Código enviado al correo. Verifícalo para continuar.", "email": user.email})

class VerificacionFinalAPIView(APIView):
    @swagger_auto_schema(request_body=EnviarCodigoSerializer)
    def post(self, request):
        serializer = EnviarCodigoSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        user_identifier = serializer.validated_data['user']
        code = serializer.validated_data.get('code')

        # Intentar buscar usuario por email o username
        try:
            validated_user = Usuario.objects.get(email=user_identifier)
        except Usuario.DoesNotExist:
            try:
                validated_user = Usuario.objects.get(username=user_identifier)
            except Usuario.DoesNotExist:
                return Response({"detail": "Usuario no encontrado."}, status=400)

        # Buscar verificación
        try:
            verificacion = EmailVerification.objects.get(user=validated_user, code=code)
        except EmailVerification.DoesNotExist:
            return Response({"detail": "Código inválido."}, status=400)

        # Validar vigencia del código
        if not verificacion.is_valid():
            return Response({"detail": "El código ha expirado."}, status=400)

        # Generar tokens
        refresh = RefreshToken.for_user(validated_user)
        return Response({
            "mensaje": "Autenticación exitosa",
            "refresh": str(refresh),
            "access": str(refresh.access_token)
        })

# Inicio de sesión restringido para administradores
class LoginAdminAPIView(APIView):
    @swagger_auto_schema(request_body=LoginSerializer)
    def post(self, request, *args, **kwargs):
        username_or_email_or_doc = request.data.get('username')
        password = request.data.get('password')

        if not username_or_email_or_doc or not password:
            return Response(
                {"detail": "Se requieren 'username' y 'password' para autenticarse"},
                status=status.HTTP_400_BAD_REQUEST
            )

        User = get_user_model()

        user = None
        for field in ['username', 'email', 'numero_documento']:
            try:
                user = User.objects.get(**{field: username_or_email_or_doc})
                break
            except User.DoesNotExist:
                continue
        
        if not user:
            return Response(
                {"detail": "No se encontró una cuenta con el nombre de usuario, correo o documento proporcionado"},
                status=status.HTTP_404_NOT_FOUND
            )

        user_auth = authenticate(request, username=user.username, password=password)

        if user_auth is None:
            return Response({"detail": "Credenciales incorrectas"}, status=status.HTTP_401_UNAUTHORIZED)

        if user_auth.tipo_usuario not in ['admin', 'soporte']:
            return Response(
                {"detail": "Acceso denegado. Solo administradores o personal de soporte pueden iniciar sesión."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        verificacion, created = EmailVerification.objects.get_or_create(user=user_auth)
        verificacion.generate_code() 
        user_auth.email_user(
            subject="Código de verificación",
            message=f"Tu código de verificación es: {verificacion.code}"
        )
        
        return Response({"mensaje": "Código de verificación enviado al correo registrado."})

#verificacion final 2fa para administradores        
class VerificacionFinalAdminAPIView(APIView):
    @swagger_auto_schema(request_body=EnviarCodigoSerializer)
    def post(self, request):
        serializer = EnviarCodigoSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        user_identifier = serializer.validated_data['user']
        code = serializer.validated_data.get('code')

        # Intentar buscar usuario por email o username
        try:
            validated_user = Usuario.objects.get(email=user_identifier)
        except Usuario.DoesNotExist:
            try:
                validated_user = Usuario.objects.get(username=user_identifier)
            except Usuario.DoesNotExist:
                return Response({"detail": "Usuario no encontrado."}, status=400)

        # Buscar verificación
        try:
            verificacion = EmailVerification.objects.get(user=validated_user, code=code)
        except EmailVerification.DoesNotExist:
            return Response({"detail": "Código inválido."}, status=400)

        # Validar vigencia del código
        if not verificacion.is_valid():
            return Response({"detail": "El código ha expirado."}, status=400)
        
        if validated_user.tipo_usuario not in ['admin', 'soporte']:
            return Response({"detail": "Acceso restringido a administradores y soporte."}, status=403)


        # Generar tokens
        refresh = RefreshToken.for_user(validated_user)
        return Response({
            "mensaje": "Autenticación exitosa",
            "refresh": str(refresh),
            "access": str(refresh.access_token)
        })

# Vista para registro general de nuevos usuarios      
class RegisterAPIView(APIView):
    @swagger_auto_schema(request_body=UsuarioRegisterSerializer)
    def post(self, request):
        serializer = UsuarioRegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Usuario registrado exitosamente."}, status=status.HTTP_201_CREATED)
        print("Errores del serializer:", serializer.errors) 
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
@permission_classes([IsAuthenticated, IsAdmin])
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


# Vista para actualizar información de contacto de un usuario
@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def actualizarPerfilView(request, **kwargs):
    set_current_user(request.user)    
    # Obtener Argumentos de la petición
    idUsuario = request.user.id

    # Consultar usuario
    try:
        usuario = Usuario.objects.get(id=idUsuario)
    except Usuario.DoesNotExist:
        return Response({"detail": "No se ha encontrado un usuario con este id"},status=status.HTTP_404_NOT_FOUND)
    
    serializer = ActualizarPerfilSerializer(usuario, data=request.data, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Datos de contacto actualizados"},status=status.HTTP_200_OK)
            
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
            codigo_obj, _ = EmailVerification.objects.get_or_create(user=usuario)    
            codigo_obj.generate_code() 
            usuario.email_user(
                subject="Código de verificación",
                message=f"Tu código de verificación es: {codigo_obj.code}",
            )
            return Response({"mensaje": "Código enviado al correo."}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    
class VerificarCodigoVerificacionView(APIView):
    @swagger_auto_schema(request_body=EnviarCodigoSerializer)
    def post(self, request):
        serializer = EnviarCodigoSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            code = serializer.validated_data.get('code')

            try:
                usuario = Usuario.objects.get(email=email)
                verificacion = EmailVerification.objects.get(user=usuario, code=code)
            except (Usuario.DoesNotExist, EmailVerification.DoesNotExist):
                return Response({"detail": "Código inválido o usuario no encontrado."}, status=status.HTTP_400_BAD_REQUEST)

            if verificacion.is_valid():
                return Response({"mensaje": "Código válido."}, status=status.HTTP_200_OK)
            else:
                return Response({"error": "El código ha expirado."}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CambiarContraView(APIView):
    permission_classes = [IsAuthenticated]
    @swagger_auto_schema(request_body=CambiarContraSerializer)
    def post(self, request):
        user = request.user
        serializer = CambiarContraSerializer(data=request.data, context={'request': request})

        if serializer.is_valid():
            if not user.check_password(serializer.validated_data['old_password']):
                return Response({"old_password": "La contraseña actual es incorrecta."},
                                status=status.HTTP_400_BAD_REQUEST)

            user.set_password(serializer.validated_data['new_password'])
            user.save()
            return Response({"detail": "Contraseña actualizada correctamente."}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class RecuperarContraView(APIView):
    permission_classes = [AllowAny]  # No requiere autenticación

    @swagger_auto_schema(request_body=RecuperarContraSerializer)
    def post(self, request):
        User = get_user_model()
        serializer = RecuperarContraSerializer(data=request.data)

        if serializer.is_valid():
            email = serializer.validated_data['email']
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                # No revelar si el correo está registrado o no (seguridad)
                return Response({
                    "detail": "Si el correo está registrado, se enviará una nueva contraseña."
                }, status=status.HTTP_200_OK)

            # Generar una contraseña aleatoria segura
            new_password = get_random_string(length=10)
            user.set_password(new_password)
            user.save()

            try:
                user.email_user(
                    subject="Recuperación de contraseña",
                    message=f"Hola {user.username},\n\n"
                            f"Tu nueva contraseña es: {new_password}\n\n"
                            "Por seguridad, cámbiala después de iniciar sesión.\n\n"
                            "Si no solicitaste este cambio, por favor contacta al soporte."
                )
                return Response({
                    "detail": "Se ha enviado un correo con tu nueva contraseña si el correo está registrado."
                }, status=status.HTTP_200_OK)
            except Exception as e:
                return Response({
                    "detail": "La contraseña fue restablecida, pero falló el envío del correo.",
                    "error": str(e)
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ValidarIdentidadFechaView(APIView):
    permission_classes = [IsAuthenticated]
    @swagger_auto_schema(request_body=ValidarIdentidadFechaSerializer)
    def post(self, request, *args, **kwargs):
        documento_id = request.data.get('documento_id')
        fecha_expedicion = request.data.get('fecha_expedicion')  # formato: YYYY-MM-DD

        if not documento_id or not fecha_expedicion:
            return Response({'error': 'Parámetros incompletos.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            documento = get_object_or_404(Documento, id=documento_id)
            fecha_expedicion_input = datetime.strptime(fecha_expedicion, '%Y-%m-%d').date()
        except ValueError:
            return Response({'error': 'Formato de fecha incorrecto.'}, status=status.HTTP_400_BAD_REQUEST)

        if documento.fecha_expedicion == fecha_expedicion_input:
            # Buscar el último reporte activo de este documento
            reporte = Reporte.objects.filter(id_documento=documento, estado='aprobado').order_by('-fecha_reporte').first()
            if not reporte:
                return Response({'error': 'No se encontró reporte válido asociado.'}, status=status.HTTP_404_NOT_FOUND)

            usuario = reporte.id_usuario
            # Puedes limitar qué datos expones con un serializer personalizado
            data = {
                'nombre': f'{usuario.first_name} {usuario.last_name}',
                'telefono': usuario.telefono,
                #'direccion': usuario.direccion,
                'email': usuario.email,
            }
            return Response(data, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Fecha de expedición incorrecta.'}, status=status.HTTP_403_FORBIDDEN)