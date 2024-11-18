from django.db import models

# Create your models here.
class Documento(models.Model):
    numero_documento=models.CharField(
        max_length=16
    )
    tipo_documento=models.CharField(
        max_length=16,
        choices=[('cc', 'Cédula de Ciudadanía'), ('ce', 'Cédula de Extrangería'), ('ti', 'Tarjeta de Identidad')],
        default='cc'
    )
    nombre_propietario=models.CharField(
        max_length=64
    )
    foto_documento=models.CharField(
        max_length=128,
        null=True,
        blank=True,
        default=None
    )