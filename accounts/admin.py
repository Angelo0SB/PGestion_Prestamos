from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Perfil, Usuario

class CustomUserAdmin(UserAdmin):
    model = Usuario
    list_display = ('email', 'nombre_completo', 'perfil', 'is_staff', 'is_active',)
    list_filter = ('is_staff', 'is_active', 'perfil',)
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Información Personal', {'fields': ('nombre_completo', 'perfil')}),
        ('Permisos', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Fechas Importantes', {'fields': ('last_login', 'fecha_creacion', 'fecha_actualizacion')}),
    )
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion', 'last_login') 
    search_fields = ('email', 'nombre_completo',)
    ordering = ('email',)


admin.site.register(Usuario, CustomUserAdmin)
admin.site.register(Perfil)