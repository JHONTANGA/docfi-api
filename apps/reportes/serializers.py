from rest_framework.serializers import ModelSerializer, Serializer
from rest_framework import serializers
from apps.reportes.models import Reporte
from apps.documentos.models import Documento

class ReporteSerializer(ModelSerializer):
    class Meta:
        model = Reporte
        fields = '__all__'

class CrearReporteSerializer(ModelSerializer):
    numero_documento = serializers.CharField(write_only=True, required=True)
    tipo_documento = serializers.CharField(write_only=True, required=True)
    foto_documento = serializers.ImageField(write_only=True, required=False, allow_null=True)  # <- CAMBIADO
    nombre_propietario = serializers.CharField(write_only=True, required=True)
    fecha_expedicion = serializers.CharField(write_only=True, required=True)
    id_documento = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Reporte
        fields = [
            'fecha_reporte',
            'ubicacion_perdida',
            'id_usuario',
            'detalle_reporte',
            'id_documento',
            'estado',
            'numero_documento',
            'tipo_documento',
            'foto_documento',
            'nombre_propietario',
            'fecha_expedicion'
        ]

class CambiarEstadoReporteSerializer(ModelSerializer):
    class Meta:
        model = Reporte
        fields = ['estado']

class ActualizarReporteSerializer(ModelSerializer):
    class Meta:
        model = Reporte
        fields = ['detalle_reporte', 'ubicacion_perdida']