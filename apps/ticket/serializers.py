from rest_framework.serializers import ModelSerializer
from rest_framework import serializers
from apps.ticket.models import Ticket

class TicketSerializer(ModelSerializer):
    imagen = serializers.SerializerMethodField()  

    class Meta:
        model = Ticket
        fields = '__all__'

    def get_imagen(self, obj):
        request = self.context.get('request')
        if obj.imagen is None or obj.imagen == "":
            return None
        try:
            if obj.imagen and hasattr(obj.imagen, 'url'):
                return request.build_absolute_uri(obj.imagen.url)
        except ValueError:
            return None  

        return None 

class TicketListadoSerializer(ModelSerializer):
    imagen = serializers.SerializerMethodField()  
    tomado_por = serializers.SerializerMethodField()

    class Meta:
        model = Ticket
        fields = ['id', 'titulo', 'imagen', 'fecha', 'estado', 'tomado_por']

    def get_imagen(self, obj):
        request = self.context.get('request')
        if obj.imagen and hasattr(obj.imagen, 'url'):
            return request.build_absolute_uri(obj.imagen.url)
        return None

    def get_tomado_por(self, obj):
        return obj.tomado_por.username if obj.tomado_por else None

class CambiarEstadoTicketSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['estado']
#esto es mientras sera opcional subir una img 
class CrearTicketSerializer(ModelSerializer):
    imagen = serializers.ImageField(required=False)

    class Meta:
        model = Ticket
        fields = ['titulo', 'correo', 'nombre', 'telefono', 'imagen', 'fecha', 'info', 'estado']

class UsuarioAsignadoTicketSerializer(ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['tomado_por']
