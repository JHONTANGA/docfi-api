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
    foto_documento=models.ImageField(
        upload_to='documentos/',
        null=True,
        blank=True,
    )
    fecha_expedicion=models.DateField(
        null=False,
        verbose_name='Fecha de expedición'
    )


    
