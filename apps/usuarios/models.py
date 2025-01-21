from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    # Campos adicionales
    tipo_documento = models.CharField(
        max_length=16,
        choices=[('cc', 'Cédula de Ciudadanía'), ('ce', 'Cédula de Extrangería'), ('ti', 'Tarjeta de Identidad')],
        default='cc'
    )
    numero_documento = models.CharField(max_length=15,null=True,unique=True)
    telefono = models.CharField(max_length=15, null=True, blank=True)
    direccion = models.CharField(max_length=255, null=True, blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    tipo_usuario = models.CharField(
        max_length=20,
        choices=[('usuario', 'Usuario'), ('admin', 'Administrador'), ('soporte', 'Soporte')],
        default='usuario',
    )

    
    #def save(self, *args, **kwargs):
    #    # Actualiza los campos is_staff e is_superuser basados en tipo_usuario
    #    if self.tipo_usuario == 'admin':
    #        self.is_staff = True
    #    else:
    #        self.is_staff = False
    #    super().save(*args, **kwargs)

    def __str__(self):
        return self.first_name
    class Meta:
        ordering = ['id']