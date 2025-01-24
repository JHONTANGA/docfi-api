from rest_framework.serializers import ModelSerializer
from apps.pqrs.models import Pqrs

class PqrsSerializer(ModelSerializer):
    class Meta:
        model = Pqrs
        fields='__all__'