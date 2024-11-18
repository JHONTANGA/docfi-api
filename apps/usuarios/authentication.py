from django.contrib.auth.backends import BaseBackend
from django.contrib.auth import get_user_model
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

class CustomAuthenticationBackend(BaseBackend):
    def authenticate(self, request, username=None, password=None):
        UserModel = get_user_model()
        username_str = str(username)
        
        # Optimiza la búsqueda en base a una verificación directa de tipo
        def es_correo(username_str):
            try:
                validate_email(username_str)
                return True
            except ValidationError:
                return False

        # Elige el campo correcto para la búsqueda
        field_name = "email" if es_correo(username_str) else "numero_documento" if username_str.isdigit() else "username"
        try:
            # Una única consulta para encontrar al usuario
            user = UserModel.objects.get(**{field_name: username_str})
        except UserModel.DoesNotExist:
            return None

        # Verificar la contraseña y estado del usuario en una misma operación
        if user.check_password(password) and user.is_active:
            return user
        return None

    def get_user(self, user_id):
        UserModel = get_user_model()
        try:
            return UserModel.objects.get(pk=user_id)
        except UserModel.DoesNotExist:
            return None
