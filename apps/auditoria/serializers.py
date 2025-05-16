from rest_framework import serializers
from apps.auditoria.models import Auditoria

class AuditoriaSerializer(serializers.ModelSerializer):
    usuario = serializers.StringRelatedField()  

    class Meta:
        model = Auditoria
        fields = ['id', 'usuario', 'accion', 'modelo_afectado', 'id_objeto', 'datos', 'fecha']
