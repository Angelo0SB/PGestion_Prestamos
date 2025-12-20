from django.db import models
from django.contrib.auth.models import AbstractUser
from core.models import TimestampModel  


class Usuario(AbstractUser, TimestampModel):
    """
    Modelo de Usuario personalizado (Empleado).
    """
    email = models.EmailField(
        unique=True, 
        verbose_name="Correo electrónico"
    )
    
    nombre_completo = models.CharField(
        max_length=255, 
        verbose_name="Nombre completo"
    )

    USERNAME_FIELD = 'email'
    
    REQUIRED_FIELDS = ['username', 'nombre_completo']

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = "Usuario (Empleado)"
        verbose_name_plural = "Usuarios (Empleados)"