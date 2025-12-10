from django.contrib import admin
from .models import TipoDocumento, Cliente, Direccion

class DireccionInline(admin.StackedInline): 
    model = Direccion
    extra = 1

class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nombre_completo', 'tipo_documento', 'numero_documento', 'email', 'telefono')
    search_fields = ('nombres', 'apellidos', 'numero_documento', 'email')
    list_filter = ('tipo_documento',)
    inlines = [DireccionInline] 
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion')

admin.site.register(TipoDocumento)
admin.site.register(Cliente, ClienteAdmin)
