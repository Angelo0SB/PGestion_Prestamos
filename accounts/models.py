from django.db import models
from django.contrib.auth.models import AbstractUser
from core.models import TimestampModel  

class Perfil(TimestampModel):
    """
    Define los roles y sus permisos 
    dentro del sistema.
    """
    nombre = models.CharField(
        max_length=100, 
        unique=True, 
        verbose_name="Nombre del Perfil"
    )
 
    puede_crear_prestamos = models.BooleanField(
        default=False, 
        verbose_name="Puede crear préstamos"
    )
    puede_registrar_pagos = models.BooleanField(
        default=True, 
        verbose_name="Puede registrar pagos"
    )
    puede_ver_reportes = models.BooleanField(
        default=False, 
        verbose_name="Puede ver reportes"
    )

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuario"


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
    perfil = models.ForeignKey(
        Perfil,
        on_delete=models.SET_NULL, 
        null=True,
        blank=True,
        verbose_name="Perfil"
    )

    USERNAME_FIELD = 'email'
    
    REQUIRED_FIELDS = ['username', 'nombre_completo']

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = "Usuario (Empleado)"
        verbose_name_plural = "Usuarios (Empleados)"