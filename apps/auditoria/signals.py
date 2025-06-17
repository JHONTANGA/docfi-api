from django.db.models.signals import post_save, post_delete
import datetime
import decimal
from django.dispatch import receiver
from django.contrib.auth.models import AnonymousUser
from django.db.models import Model
from django.forms.models import model_to_dict
from django.db.models.fields.files import ImageFieldFile
from apps.auditoria.middleware.auditoria_user import get_current_user

#print("=====> signals.py se cargo pruebas")


def convertir_a_json_serializable(data):
    """
    diccionario para que todos los valores sean serializables a JSON.
    """
    def convertir_valor(valor):
        if isinstance(valor, datetime.datetime):
            return valor.isoformat()
        elif isinstance(valor, datetime.date):
            return valor.isoformat()
        elif isinstance(valor, decimal.Decimal):
            return float(valor)
        elif isinstance(valor, Model):
            return str(valor)
        elif isinstance(valor, ImageFieldFile):
            return valor.url if valor else None
        elif isinstance(valor, list):
            return [convertir_valor(v) for v in valor]
        elif isinstance(valor, dict):
            return {k: convertir_valor(v) for k, v in valor.items()}
        return valor

    return {k: convertir_valor(v) for k, v in data.items()}

def get_auditoria_model():
    try:
        from apps.auditoria.models import Auditoria
        return Auditoria
    except ImportError:
        return None

@receiver(post_save)
def registrar_creacion_actualizacion(sender, instance, created, **kwargs):
    if sender.__name__ == "Auditoria":
        return

    Auditoria = get_auditoria_model()
    if Auditoria is None:
        # manejando las mimgraciones 
        return

    usuario_actual = get_current_user()
    if isinstance(usuario_actual, AnonymousUser) or usuario_actual is None:
        usuario_actual = None

    Auditoria.objects.create(
        usuario=usuario_actual,
        accion='creado' if created else 'modificado',
        modelo_afectado=sender.__name__,
        id_objeto=instance.pk,
        datos=convertir_a_json_serializable(model_to_dict(instance))
    )

@receiver(post_delete)
def registrar_eliminacion(sender, instance, **kwargs):
    if sender.__name__ == "Auditoria":
        return

    Auditoria = get_auditoria_model()
    if Auditoria is None:
        return

    usuario_actual = get_current_user()
    if usuario_actual is None or isinstance(usuario_actual, AnonymousUser):
        return

    Auditoria.objects.create(
        usuario=usuario_actual,
        accion='eliminado',
        modelo_afectado=sender.__name__,
        id_objeto=instance.pk,
        datos=convertir_a_json_serializable(model_to_dict(instance))

    )
