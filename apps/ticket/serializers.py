from rest_framework.serializers import ModelSerializer
from apps.ticket.models import Ticket

class TicketSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = '__all__'

class TicketListadoSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['id', 'titulo', 'imagen', 'fecha', 'estado', 'tomado_por']

class CambiarEstadoTicketSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['estado']

class CrearTicketSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['titulo', 'correo', 'nombre', 'telefono', 'imagen', 'fecha', 'estado']