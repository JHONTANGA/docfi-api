from django.db import models
from apps.usuarios.models import Usuario
from apps.documentos.models import Documento

# Create your models here.
class Reporte(models.Model):
    id_usuario=models.ForeignKey(
        Usuario,
        on_delete=models.DO_NOTHING
    )
    fecha_reporte=models.DateTimeField()
    ubicacion_perdida=models.CharField(
        max_length=256
    )
    detalle_reporte=models.CharField(
        max_length=528,
        null=True,
        blank=True,
        default=None
    )
    estado=models.CharField(
        max_length=16
    )
    id_documento=models.ForeignKey(
        Documento,
        on_delete=models.DO_NOTHING
    )