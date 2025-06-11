from django.shortcuts import render
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from rest_framework.viewsets import ModelViewSet
from apps.pqrs.models import Pqrs
from apps.pqrs.serializers import PqrsSerializer, PqrsListadoSerializer, CambiarEstadoPqrsSerializer, UsuarioAsignadoPqrsSerializer
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.decorators import permission_classes, api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from apps.usuarios.permissions import IsDesktop, IsSoporte
from apps.auditoria.middleware.auditoria_user import set_current_user
from drf_yasg.utils import swagger_auto_schema

# Create your views here.
class PqrsView(ModelViewSet):
    serializer_class = PqrsSerializer
    permission_class = [IsAuthenticated, IsAdminUser]
    queryset = Pqrs.objects.all()


# Obtener listado de pqrs + busqueda
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def listadoPqrsView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1

    titulo = request.GET.get('titulo', '')
    estado = request.GET.get('estado', '').strip()

    # Traer pqrs asignadas al correo del usuario con sesion iniciada
    pqrs = Pqrs.objects.filter(correo=request.user.email)

    # Filtrar los pqrs por titulo ingresado en busqueda
    if titulo:
        pqrs = pqrs.filter(titulo__icontains=titulo)

    # Filtrar los pqrs por estado en caso de estar presente
    if estado:
        pqrs = pqrs.filter(estado=estado)

    # Paginación
    page = request.GET.get('page', 1)
    paginator = Paginator(pqrs, 10)
    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    serializer = PqrsListadoSerializer(data, context={'request': request}, many=True)

    if data.has_next():
        nextPage = data.next_page_number()
    if data.has_previous():
        previousPage = data.previous_page_number()

    return Response({
        'data': serializer.data,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': f'pqrs/listado/?titulo={titulo}&estado={estado}&page={nextPage}',
        'prevlink': f'pqrs/listado/?titulo={titulo}&estado={estado}&page={previousPage}',
    })

# Obtener listado de pqrs (admins) + busqueda
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSoporte])
def listadoPqrsAdminView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1

    titulo = request.GET.get('titulo', '')
    estado = request.GET.get('estado', '').strip()

    pqrs = Pqrs.objects.all()

    # Filtrar los pqrs por titulo ingresado en busqueda
    if titulo:
        pqrs = pqrs.filter(titulo__icontains=titulo)

    # Filtrar los pqrs por estado en caso de estar presente
    if estado:
        pqrs = pqrs.filter(estado=estado)

    # Paginación
    page = request.GET.get('page', 1)
    paginator = Paginator(pqrs, 10)
    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    serializer = PqrsListadoSerializer(data, context={'request': request}, many=True)

    if data.has_next():
        nextPage = data.next_page_number()
    if data.has_previous():
        previousPage = data.previous_page_number()

    return Response({
        'data': serializer.data,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': f'pqrs/admin/listado/?titulo={titulo}&estado={estado}&page={nextPage}',
        'prevlink': f'pqrs/admin/listado/?titulo={titulo}&estado={estado}&page={previousPage}',
    })

# Obtener datos de pqrs por ID
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsDesktop])
def obtenerPqrsID(self, **kwargs):
    # Obtener Argumentos de la petición
    idPqrs = kwargs.get('idPqrs')

    try:
        pqrs = Pqrs.objects.get(id=idPqrs)
    except Pqrs.DoesNotExist:
        return Response({"Detail": "Pqrs no encontrado"}, status=status.HTTP_404_NOT_FOUND)
    
    return Response({
        "titulo": pqrs.titulo,
        "detalles": pqrs.detalles,
        "correo": pqrs.correo,
        "nombre": pqrs.nombre,
        "fecha": pqrs.fecha,
        "estado": pqrs.estado,
        "tipo_pqrs": pqrs.tipo_pqrs,
        "tomado_por": pqrs.tomado_por.username if pqrs.tomado_por else None
    }, status=status.HTTP_200_OK)

# Vista para crear un PQRS
@swagger_auto_schema(method='post',request_body=PqrsSerializer)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def CrearPqrsView(request, **kwargs):
    serializer = PqrsSerializer(data=request.data)
    set_current_user(request.user)
    if serializer.is_valid():
        serializer.save(estado='Espera')
        return Response({"message": "PQRS creado exitosamente."}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Cambiar estados del pqrs por parte de administradores
# Recibe ID del pqrs y el estado como string
# Estados: Espera, Proceso, Finalizado

@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsDesktop])
def cambiarEstadoPqrsView(request, **kwargs):
    set_current_user(request.user)
    # Obtener Argumentos de la petición
    idPqrs = kwargs.get('idPqrs')
    estado = kwargs.get('estado')
    try:
        pqrs = Pqrs.objects.get(id=idPqrs)
    except Pqrs.DoesNotExist:
        return Response({"detail": "No se ha encontrado un pqrs con este id"},status=status.HTTP_404_NOT_FOUND)
    
    serializer = CambiarEstadoPqrsSerializer(pqrs, data={"estado": estado}, partial=True)
    
    if serializer.is_valid():
        # Validar tipo de estado recibido en los argumentos de la petición
        match estado:
            case "Espera":
                serializer.save()
                return Response({"message": "Estado actualizado a: Espera"},status=status.HTTP_200_OK)
            case "Proceso":
                serializer.save()
                return Response({"message": "Estado actualizado a: Proceso"},status=status.HTTP_200_OK)
            case "Finalizado":
                serializer.save()
                return Response({"message": "Estado actualizado a: Finalizado"},status=status.HTTP_200_OK)
            case _:
                return Response({"detail": "Estado no valido, Opciones: Espera, Proceso, Finalizado"},status=status.HTTP_400_BAD_REQUEST)
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

# Hacer que un usuario de soporte tome un pqrs
@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsSoporte])
def usuarioAsignadoPqrsView(request, **kwargs):
    set_current_user(request.user)    
    # Obtener Argumentos de la petición
    idPqrs = kwargs.get('idPqrs')
    try:
        pqrs = Pqrs.objects.get(id=idPqrs)
    except Pqrs.DoesNotExist:
        return Response({"detail": "No se ha encontrado un pqrs con este id"},status=status.HTTP_404_NOT_FOUND)
    
    serializer = UsuarioAsignadoPqrsSerializer(pqrs, data={"tomado_por": request.user.id}, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Pqrs tomado por: " + request.user.username},status=status.HTTP_200_OK)
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)