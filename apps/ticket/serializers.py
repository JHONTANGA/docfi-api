from rest_framework.serializers import ModelSerializer
from rest_framework import serializers
from apps.ticket.models import Ticket

class TicketSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = '__all__'

class TicketListadoSerializer(ModelSerializer):
    tomado_por = serializers.SerializerMethodField()
    class Meta:
        model = Ticket
        fields = ['id', 'titulo', 'imagen', 'fecha', 'estado', 'tomado_por']

    def get_tomado_por(self, obj):
        return obj.tomado_por.username if obj.tomado_por else None

class CambiarEstadoTicketSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['estado']

class CrearTicketSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['titulo', 'correo', 'nombre', 'telefono', 'imagen', 'fecha','info','estado']

class UsuarioAsignadoTicketSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields=['tomado_por']