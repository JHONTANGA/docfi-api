from django.contrib.auth.models import AbstractUser
from django.db import models

import random

class Usuario(AbstractUser):
    tipo_documento = models.CharField(
        max_length=16,
        choices=[('cc', 'Cédula de Ciudadanía'), ('ce', 'Cédula de Extrangería'), ('ti', 'Tarjeta de Identidad')],
        default='cc'
    )
    numero_documento = models.CharField(max_length=15, null=True, unique=True)
    telefono = models.CharField(max_length=15, null=True, blank=True)
    direccion = models.CharField(max_length=255, null=True, blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    tipo_usuario = models.CharField(
        max_length=20,
        choices=[('usuario', 'Usuario'), ('admin', 'Administrador'), ('soporte', 'Soporte')],
        default='usuario',
    )

    def __str__(self):
        return self.first_name

    class Meta:
        ordering = ['id']


class EmailVerification(models.Model):
    user = models.OneToOneField(Usuario, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def generate_code(self):
        self.code = ''.join(random.choices('0123456789', k=6))
        self.save()

    def __str__(self):
        return f"Código para {self.user.username} - {self.code}"
