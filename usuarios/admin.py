from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = (
        (None, {'fields': ('username', 'cedula', 'password')}),
        ('Información personal', {'fields':('first_name', 'last_name', 'email')}),
        ('Permisos',{'fields':('rol', 'is_active')})
    )
    add_fieldsets = (
        (None,{'fields':('username', 'cedula', 'password1', 'password2')}),
        ('Datos adicionales', {'fields':('rol',)}),
    )