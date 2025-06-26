from django.shortcuts import render
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from apps.ticket.models import Ticket
from apps.ticket.serializers import TicketSerializer, TicketListadoSerializer, CambiarEstadoTicketSerializer, CrearTicketSerializer, UsuarioAsignadoTicketSerializer
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.decorators import permission_classes, api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from apps.usuarios.permissions import IsDesktop, IsSoporte
from apps.auditoria.middleware.auditoria_user import set_current_user
from drf_yasg.utils import swagger_auto_schema

# Create your views here.
class TicketView(ModelViewSet):
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = Ticket.objects.all()

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def listadoTicketsView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1

    titulo = request.GET.get('titulo', '')
    estado = request.GET.get('estado', '').strip()

    # Traer pqrs asignadas al correo del usuario con sesion iniciada
    ticket = Ticket.objects.filter(correo=request.user.email)

    # Filtrar los pqrs por titulo ingresado en busqueda
    if titulo:
        ticket = ticket.filter(titulo__icontains=titulo)

    # Filtrar los pqrs por estado en caso de estar presente
    if estado:
        ticket = ticket.filter(estado=estado)

    # Paginación
    page = request.GET.get('page', 1)
    paginator = Paginator(ticket, 10)
    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    serializer = TicketListadoSerializer(data, context={'request': request}, many=True)

    if data.has_next():
        nextPage = data.next_page_number()
    if data.has_previous():
        previousPage = data.previous_page_number()

    return Response({
        'data': serializer.data,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': f'ticket/listado/?titulo={titulo}&estado={estado}&page={nextPage}',
        'prevlink': f'ticket/listado/?titulo={titulo}&estado={estado}&page={previousPage}',
    })
# Obtener listado de tickets + busqueda
@api_view(['GET'])
# El permiso IsDesktop Valida si es admin o soporte
@permission_classes([IsAuthenticated, IsSoporte])
def listadoTicketsAdminView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1

    titulo = request.GET.get('titulo', '')
    estado = request.GET.get('estado', '').strip()

    tickets = Ticket.objects.all()

    # Filtrar los tickets por titulo ingresado en busqueda si se proporciona
    if titulo:
        tickets = tickets.filter(titulo__icontains=titulo)

    # Filtrar por estado si se proporciona
    if estado:
        tickets = tickets.filter(estado=estado)

    # Paginación
    page = request.GET.get('page', 1)
    paginator = Paginator(tickets, 10)
    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    serializer = TicketListadoSerializer(data, context={'request': request}, many=True)

    if data.has_next():
        nextPage = data.next_page_number()
    if data.has_previous():
        previousPage = data.previous_page_number()

    return Response({
        'data': serializer.data,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': f'ticket/admin/listado/?titulo={titulo}&estado={estado}&page={nextPage}',
        'prevlink': f'ticket/admin/listado/?titulo={titulo}&estado={estado}&page={previousPage}',
    })

# Obtener datos de ticket por ID
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsDesktop])
def obtenerTicketID(request, idTicket):
    # Obtener Argumentos de la petición
    idTicket =idTicket

    try:
        ticket = Ticket.objects.get(id=idTicket)
    except Ticket.DoesNotExist:
        return Response({"Detail": "Ticket no encontrado"}, status=status.HTTP_404_NOT_FOUND)

    imagen_url = None
    if ticket.imagen:  
        try:
            imagen_url = request.build_absolute_uri(ticket.imagen.url)  
        except ValueError:
            imagen_url = None 

    return Response({
        "titulo": ticket.titulo,
        "correo": ticket.correo,
        "nombre": ticket.nombre,
        "imagen": imagen_url,  
        "fecha": ticket.fecha,
        "info": ticket.info,
        "estado": ticket.estado,
        "tomado_por": ticket.tomado_por.username if ticket.tomado_por else None
    }, status=status.HTTP_200_OK)

# Vista para crear un Ticket
@swagger_auto_schema(method='post',request_body=CrearTicketSerializer)
@api_view(['POST'])
@permission_classes([IsAuthenticated])    
def CrearTicketView(request, **kwargs):
    set_current_user(request.user)
    serializer = CrearTicketSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(estado='Espera')
        return Response({"message": "Ticket creado exitosamente."}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Cambiar estados del ticket por parte de administradores
# Recibe ID del ticket y el estado como string
# Estados: Espera, Proceso, Finalizado

@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsDesktop])
def cambiarEstadoTicketView(request, **kwargs):
    set_current_user(request.user)
    # Obtener Argumentos de la petición
    idTicket = kwargs.get('idTicket')
    estado = kwargs.get('estado')
    try:
        ticket = Ticket.objects.get(id=idTicket)
    except Ticket.DoesNotExist:
        return Response({"detail": "No se ha encontrado un ticket con este id"},status=status.HTTP_404_NOT_FOUND)
    
    serializer = CambiarEstadoTicketSerializer(ticket, data={"estado": estado}, partial=True)
    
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

# Hacer que un usuario de soporte tome un ticket
@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsSoporte])
def usuarioAsignadoTicketView(request, **kwargs):
    set_current_user(request.user)    
    # Obtener Argumentos de la petición
    idTicket = kwargs.get('idTicket')
    try:
        ticket = Ticket.objects.get(id=idTicket)
    except Ticket.DoesNotExist:
        return Response({"detail": "No se ha encontrado un ticket con este id"},status=status.HTTP_404_NOT_FOUND)
    
    serializer = UsuarioAsignadoTicketSerializer(ticket, data={"tomado_por": request.user.id}, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Ticket tomado por: " + request.user.username},status=status.HTTP_200_OK)
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)