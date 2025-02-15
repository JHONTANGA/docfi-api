from rest_framework.serializers import ModelSerializer
from apps.pqrs.models import Pqrs

class PqrsSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields='__all__'

class PqrsListadoSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields = ['id', 'titulo', 'estado', 'fecha', 'nombre', 'tipo_pqrs', 'tomado_por']

class CambiarEstadoPqrsSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields=['estado']

class CrearPqrsSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields = ['titulo', 'correo', 'nomnre', 'telefono', 'detalles', 'estado', 'fecha', 'tipo_pqrs']