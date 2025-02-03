from rest_framework.serializers import ModelSerializer
from apps.ticket.models import Ticket

class TicketSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = '__all__'

class TicketListadoSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['id', 'titulo', 'imagen', 'fecha', 'estado']