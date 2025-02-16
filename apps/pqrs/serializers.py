from rest_framework.serializers import ModelSerializer
from rest_framework import serializers
from apps.pqrs.models import Pqrs

class PqrsSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields='__all__'
class PqrsGetSerializer(ModelSerializer):
    tomado_por = serializers.StringRelatedField(read_only=True)
    class Meta:
        model = Pqrs
        fields='__all__'

class PqrsListadoSerializer(ModelSerializer):
    tomado_por = serializers.SerializerMethodField()
    class Meta:
        model = Pqrs
        fields = ['id', 'titulo', 'estado', 'fecha', 'nombre', 'tipo_pqrs', 'tomado_por']
        
    def get_tomado_por(self, obj):
        return obj.tomado_por.username if obj.tomado_por else None

class CambiarEstadoPqrsSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields=['estado']

class CrearPqrsSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields = ['titulo', 'correo', 'nombre', 'telefono', 'detalles', 'estado', 'fecha', 'tipo_pqrs']

class UsuarioAsignadoPqrsSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields=['tomado_por']