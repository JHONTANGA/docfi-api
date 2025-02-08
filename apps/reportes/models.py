from django.db import models
from apps.usuarios.models import Usuario
from apps.documentos.models import Documento

# Create your models here.
class Reporte(models.Model):
    id_usuario=models.ForeignKey(
        Usuario,
        on_delete=models.DO_NOTHING
    )
    fecha_reporte=models.DateTimeField(
        auto_now_add=True
    )
    ubicacion_perdida=models.CharField(
        max_length=256
    ) 
    detalle_reporte=models.CharField(
        max_length=528,
        null=True,
        blank=True,
        default=None
    )
    estado = models.CharField(
        max_length=32,
        choices=[
            ('en_revision', 'En revisión'), 
            ('aprobado', 'Aprobado'), 
            ('no_aprobado', 'No Aprobado'),
            ('identidad_confirmada', 'Identidad Confirmada'),
            ('entregado', 'Entregado'),
            ('archivado', 'Archivado'), 
        ],
        default='en_revision'
    )
    id_documento=models.ForeignKey(
        Documento,
        on_delete=models.DO_NOTHING
    )

    class Meta:
        ordering = ['fecha_reporte']
