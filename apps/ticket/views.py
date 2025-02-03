from django.shortcuts import render
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from apps.ticket.models import Ticket
from apps.ticket.serializers import TicketSerializer, TicketListadoSerializer
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.decorators import permission_classes, api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
# Create your views here.
class TicketView(ModelViewSet):
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]
    queryset = Ticket.objects.all()

# Obtener listado de tickets + busqueda
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def listadoTicketsView(request, **kwargs):
    data = []
    nextPage = 1
    previousPage = 1
    titulo = request.GET.get('titulo', '')

    if titulo == '':
        tickets = Ticket.objects.filter()
    else:
        # Filtrar los tickets por titulo ingresado en busqueda
        tickets = Ticket.objects.filter(titulo__icontains=titulo)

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
        'nextlink': 'ticket/listado/?titulo=' + titulo + '&page=' + str(nextPage),
        'prevlink': 'ticket/listado/?titulo=' + titulo + '&page=' + str(previousPage)
    })