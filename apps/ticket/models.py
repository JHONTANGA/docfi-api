from django.db import models
from apps.usuarios.models import Usuario

# Create your models here.
class Ticket(models.Model):
    titulo = models.CharField(
        max_length=16,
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
    imagen= models.ImageField(
        upload_to='tickets/',
        null=True,
        blank=True,
    )
    fecha = models.DateTimeField(
        auto_now_add=True
    )
    info=models.CharField(
        max_length=64,
        null=True,
        blank=True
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
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='ticket_tomado_por'
    )

    class Meta:
        ordering = ['fecha']