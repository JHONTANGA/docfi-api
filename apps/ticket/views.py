from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from apps.ticket.models import Ticket
from apps.ticket.serializers import TicketSerializer
from rest_framework.permissions import IsAuthenticated
# Create your views here.
class TicketView(ModelViewSet):
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]
    queryset = Ticket.objects.all()


