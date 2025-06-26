from rest_framework import serializers
from apps.usuarios.models import Usuario
from django.contrib.auth.password_validation import validate_password

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True)

class UsuarioRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = Usuario
        fields = ['username', 'email', 'password', 'confirm_password', 'first_name', 'last_name','tipo_documento', 'numero_documento', 'telefono', 'direccion', 'fecha_nacimiento','tipo_usuario','is_staff']

    def validate(self, data):
        # Verifica que las contraseñas coincidan
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError("Las contraseñas no coinciden.")
        return data

    def create(self, validated_data):
        # Elimina `confirm_password` ya que no es necesario para crear el usuario
        validated_data.pop('confirm_password')
        user = Usuario.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            tipo_documento=validated_data.get('tipo_documento', 'cc'),
            numero_documento=validated_data.get('numero_documento'),
            telefono=validated_data.get('telefono'),
            direccion=validated_data.get('direccion'),
            fecha_nacimiento=validated_data.get('fecha_nacimiento'),
            tipo_usuario=validated_data.get('tipo_usuario','usuario'),
            is_staff=validated_data.get('is_staff',0)
        )
        return user

class UsuarioEstadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['is_active']

class CambiarRolUsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['tipo_usuario']

class ActualizarUsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['first_name', 'last_name', 'telefono', 'direccion', 'email']

class ActualizarPerfilSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['telefono', 'direccion', 'email']

class UsuarioListadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['id', 'tipo_usuario', 'first_name', 'last_name']

class EnviarCodigoSerializer(serializers.Serializer):
    user = serializers.CharField(max_length=256, required=True)
    code = serializers.CharField(max_length=6, required=True)  

    def validate_email(self, value):
        if not Usuario.objects.filter(email=value).exists():
            raise serializers.ValidationError("No existe un usuario con ese correo.")
        return value
    
class CambiarContraSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    confirm_password = serializers.CharField(required=True)

    def validate(self, attrs):
        user = self.context['request'].user  # Accede al usuario desde el contexto

        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "Las contraseñas no coinciden."})

        if user.check_password(attrs['new_password']):
            raise serializers.ValidationError({"new_password": "La nueva contraseña no puede ser igual a la anterior."})

        return attrs
class RecuperarContraSerializer(serializers.Serializer):
    email = serializers.EmailField()
class ValidarIdentidadFechaSerializer(serializers.Serializer):
    documento_id = serializers.IntegerField()
    fecha_expedicion = serializers.DateField()