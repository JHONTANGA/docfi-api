from django.shortcuts import render
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from rest_framework.viewsets import ModelViewSet
from apps.pqrs.models import Pqrs
from apps.pqrs.serializers import PqrsSerializer, PqrsListadoSerializer
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.decorators import permission_classes, api_view
from rest_framework.response import Response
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