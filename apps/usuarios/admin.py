from django.contrib import admin
from apps.usuarios.models import Usuario
from django.contrib.auth.admin import UserAdmin

class CustomUserAdmin(UserAdmin):
    model=Usuario

admin.site.register(Usuario, CustomUserAdmin)