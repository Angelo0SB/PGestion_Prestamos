from django import forms
from django.contrib.auth.forms import UserChangeForm
from .models import Usuario

class UsuarioForm(UserChangeForm):
    """
    Formulario para editar el perfil del usuario.
    """
    
    class Meta:
        model = Usuario
        fields = ['nombre_completo', 'email']
        widgets = {
            'nombre_completo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre completo'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'correo@ejemplo.com'
            }),
        }
        labels = {
            'nombre_completo': 'Nombre Completo',
            'email': 'Correo Electrónico',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs['readonly'] = True
        self.fields['email'].help_text = 'El correo electrónico no se puede cambiar.'
