from rest_framework.serializers import ModelSerializer
from apps.pqrs.models import Pqrs

class PqrsSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields='__all__'

class PqrsListadoSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields = ['id', 'titulo', 'imagen', 'fecha', 'estado']