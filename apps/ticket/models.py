from django.db import models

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
    imagen= models.CharField(
        max_length=128,
        null=True,
        blank=True,
        default=None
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

    class Meta:
        ordering = ['fecha']