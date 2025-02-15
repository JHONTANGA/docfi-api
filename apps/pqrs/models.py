from django.db import models
from apps.usuarios.models import Usuario

# Create your models here.
class Pqrs(models.Model):
    titulo = models.CharField(
        max_length=32,
        null=False
    )
    correo = models.EmailField(
        max_length=64,
        null=False
    )
    nombre = models.CharField(
        max_length=64,
        null=False
    )
    telefono = models.CharField(
        max_length=32,
        null=False, 
    )
    tipo_pqrs = models.CharField(
        max_length=64,
        choices=[
            ('Peticiones', 'Peticiones'),
            ('Quejas', 'Quejas'),
            ('Reclamos', 'Reclamos'),
            ('Sugerencias', 'Sugerencias')
        ],
        default='Peticiones',
        null=False
    )
    detalles = models.CharField(
        max_length=128
    )
    fecha = models.DateTimeField(
        auto_now_add=True
    )
    estado = models.CharField(
        max_length=16,
        choices=[
            ('Espera', 'Espera'),
            ('Proceso', 'Proceso'),
            ('Finalizado', 'Finalizado'),
        ],
        default='Espera'
    )
    tomado_por = models.ForeignKey(
        Usuario,
        null=True,
        on_delete=models.CASCADE,
        related_name='pqrs_tomado_por'
    )

    class Meta:
        ordering = ['fecha']