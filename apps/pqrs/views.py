from django.shortcuts import render
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from rest_framework.viewsets import ModelViewSet
from apps.pqrs.models import Pqrs
from apps.pqrs.serializers import PqrsSerializer, PqrsListadoSerializer
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.decorators import permission_classes, api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView

# Create your views here.
class PqrsView(ModelViewSet):
    serializer_class = PqrsSerializer
    permission_class = [IsAuthenticated]
    queryset = Pqrs.objects.all()

# Obtener listado de pqrs + busqueda
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def listadoPqrsView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1
    titulo = request.GET.get('titulo', '')

    if titulo == '':
        tickets = Pqrs.objects.filter()
    else:
        # Filtrar los tickets por titulo ingresado en busqueda
        tickets = Pqrs.objects.filter(titulo__icontains=titulo)

    # Paginación
    page = request.GET.get('page', 1)
    paginator = Paginator(tickets, 10)
    try:
        data = paginator.page(page)
    except PageNotAnInteger:
        data = paginator.page(1)
    except EmptyPage:
        data = paginator.page(paginator.num_pages)

    serializer = PqrsSerializer(data, context={'request': request}, many=True)

    if data.has_next():
        nextPage = data.next_page_number()
    if data.has_previous():
        previousPage = data.previous_page_number()

    return Response({
        'data': serializer.data,
        'count': paginator.count,
        'numpages': paginator.num_pages,
        'nextlink': 'pqrs/listado/?titulo=' + titulo + '&page=' + str(nextPage),
        'prevlink': 'pqrs/listado/?titulo=' + titulo + '&page=' + str(previousPage)
    })

# Obtener datos de pqrs por ID
@api_view(['GET'])
@permission_classes([IsAuthenticated])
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
        "tipo_pqrs": pqrs.tipo_pqrs
    }, status=status.HTTP_200_OK)

# Vista para crear un PQRS
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def CrearPqrsView(request, **kwargs):
    serializer = PqrsSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "PQRS creado exitosamente."}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)