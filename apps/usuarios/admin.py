from django.contrib import admin
from apps.usuarios.models import Usuario
from django.contrib.auth.admin import UserAdmin

class CustomUserAdmin(UserAdmin):
    model=Usuario
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff', 'is_superuser', 'tipo_usuario']
    list_filter = ['is_staff', 'is_superuser', 'tipo_usuario', 'is_active']
admin.site.register(Usuario, CustomUserAdmin)