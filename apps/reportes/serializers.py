from rest_framework.serializers import ModelSerializer, Serializer
from apps.reportes.models import Reporte

class ReporteSerializer(ModelSerializer):
    class Meta:
        model = Reporte
        fields = '__all__'

class CambiarEstadoReporteSerializer(ModelSerializer):
    class Meta:
        model = Reporte
        fields = ['estado']

class ActualizarReporteSerializer(ModelSerializer):
    class Meta:
        model = Reporte
        fields = ['detalle_reporte', 'ubicacion_perdida']