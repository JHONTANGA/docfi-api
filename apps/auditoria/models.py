from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Auditoria(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    accion = models.CharField(max_length=50)
    modelo_afectado = models.CharField(max_length=100)
    id_objeto = models.PositiveIntegerField()
    datos = models.JSONField()
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario} {self.accion} {self.modelo_afectado} - {self.fecha}"
